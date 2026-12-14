"""Failure alerts (src/alerts.py) and MLflow strict mode (src/tracking.py), no network needed."""
import sys
import types

import pytest

from src import alerts, tracking


class _TI:
    dag_id, task_id, run_id, try_number = "t7_recsys", "download", "manual__1", 3


def test_failure_text_has_task_and_error():
    text = alerts.failure_text({"task_instance": _TI(), "exception": ValueError("db down\nstack...")})
    assert "t7_recsys.download" in text and "try 3" in text and "db down" in text
    assert "stack" not in text                       # only the first line of the error


def test_notify_failure_logs_without_channels(monkeypatch, capsys):
    for k in ("ALERT_WEBHOOK_URL", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(alerts, "ENV_FILE", "/nonexistent/.env")
    alerts.notify_failure({"ti": _TI(), "exception": RuntimeError("boom")})
    assert "ALERT: T7 pipeline FAILED" in capsys.readouterr().out


def test_notify_failure_posts_and_survives_errors(monkeypatch, capsys):
    monkeypatch.setattr(alerts, "ENV_FILE", "/nonexistent/.env")
    monkeypatch.setenv("ALERT_WEBHOOK_URL", "http://hook")
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "secret-token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "42")
    sent = []

    def fake_post(url, payload):
        sent.append((url, payload))
        if "telegram" in url:
            raise OSError(f"cannot reach {url}")

    monkeypatch.setattr(alerts, "_post", fake_post)
    alerts.notify_failure({"ti": _TI(), "exception": RuntimeError("boom")})   # must not raise
    assert sent[0] == ("http://hook", {"text": sent[0][1]["text"]}) and "boom" in sent[0][1]["text"]
    assert sent[1][1]["chat_id"] == "42"
    assert "secret-token" not in capsys.readouterr().out          # token never printed


@pytest.fixture
def fake_mlflow(monkeypatch):
    monkeypatch.setitem(sys.modules, "mlflow", types.ModuleType("mlflow"))
    monkeypatch.setattr(tracking, "_reachable", lambda uri: False)


def test_unreachable_mlflow_is_off_by_default(fake_mlflow, monkeypatch):
    monkeypatch.delenv("MLFLOW_STRICT", raising=False)
    with tracking.mlflow_run("x", enabled=True) as run:
        assert not run.on


def test_unreachable_mlflow_fails_in_strict_mode(fake_mlflow, monkeypatch):
    monkeypatch.setenv("MLFLOW_STRICT", "1")
    with pytest.raises(tracking.MlflowUnavailable):
        with tracking.mlflow_run("x", enabled=True):
            pass


def test_strict_mode_ignored_without_flag(monkeypatch):
    monkeypatch.setenv("MLFLOW_STRICT", "1")
    with tracking.mlflow_run("x", enabled=False) as run:   # no --mlflow: nothing to be strict about
        assert not run.on
