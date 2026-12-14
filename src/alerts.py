"""Failure alerts for the Airflow DAG (airflow/dags/t7_recsys.py, on_failure_callback).

Always prints a clear line to the task log. If ALERT_WEBHOOK_URL is set (environment or .env) (Slack-style incoming
webhook, Mattermost, etc.) it also POSTs {"text": ...}; if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID
are set it sends the same text to Telegram. A broken alert channel never raises: the task has
already failed, the alert must not hide the real error.
"""
from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"   # same .env as the DB password


def failure_text(context: dict) -> str:
    """Builds the message from an Airflow callback context (works with a plain dict in tests)."""
    ti = context.get("task_instance") or context.get("ti")
    dag_id = getattr(ti, "dag_id", "?")
    task_id = getattr(ti, "task_id", "?")
    run_id = context.get("run_id") or getattr(ti, "run_id", "?")
    try_number = getattr(ti, "try_number", "?")
    err = context.get("exception")
    err_line = str(err).strip().splitlines()[0][:300] if err else "no exception text"
    return (f"T7 pipeline FAILED: {dag_id}.{task_id} (run {run_id}, try {try_number})\n"
            f"Error: {err_line}")


def _post(url: str, payload: dict) -> None:
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=10)


def notify_failure(context: dict) -> str:
    """on_failure_callback: log + optional webhook/Telegram. Returns the text (handy for tests)."""
    text = failure_text(context)
    try:
        from dotenv import load_dotenv
        load_dotenv(ENV_FILE)          # ALERT_WEBHOOK_URL / TELEGRAM_* can live in .env
    except ImportError:
        pass
    print("ALERT: " + text.replace("\n", " | "))
    webhook = os.getenv("ALERT_WEBHOOK_URL")
    if webhook:
        try:
            _post(webhook, {"text": text})
        except Exception as e:  # noqa: BLE001
            print(f"alert: webhook not sent ({e})")
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if token and chat:
        try:
            _post(f"https://api.telegram.org/bot{token}/sendMessage", {"chat_id": chat, "text": text})
        except Exception as e:  # noqa: BLE001
            print(f"alert: telegram not sent ({type(e).__name__})")   # no URL: it holds the token
    return text
