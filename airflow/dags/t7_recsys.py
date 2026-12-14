"""T7 pipeline in Airflow: the same commands as in README, one task each.

check_db -> download -> offline_eval -> build (dry run + CSV) -> [write_gate] -> write_run

Nothing is written to the DB unless the run is triggered with write=true, so a manual
"Trigger" never spends eval.score_run quota by accident. Every step logs to MLflow (--mlflow).

Failures: each task retries twice (2 min apart) and, once it finally fails, src.alerts.notify_failure
writes an ALERT line to the log (+ webhook / Telegram if configured). write_run never retries: a second
try could write twice or spend one more eval.score_run. MLFLOW_STRICT=1 (docker-compose) makes a dead
MLflow server a failure too, instead of a run with no logs.

MLflow: one DAG run = one parent run "<run_name> (pipeline)" with offline_eval, build and write nested
under it, all tagged pipeline_run_id=<Airflow run_id> (T7_PIPELINE_RUN, see src/tracking.py).
"""
from __future__ import annotations

from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.standard.operators.python import ShortCircuitOperator
from airflow.sdk import DAG, Param

from src.alerts import notify_failure   # PYTHONPATH=/opt/t7 (docker-compose)

PROJECT = "/opt/t7"                    # the repo, mounted by airflow/docker-compose.yaml
PY = f"cd {PROJECT} && python -m"
CSV = "out/airflow/{{ params.run_name }}"
# groups this DAG run's MLflow runs under one parent; append_env keeps PATH, MLFLOW_* etc.
MLFLOW_ENV = {"T7_PIPELINE_RUN": "{{ run_id }}", "T7_PIPELINE_NAME": "{{ params.run_name }}"}

DEFAULT_ARGS = {
    "retries": 2,                      # network / Tailscale / MLflow hiccups usually pass in a minute
    "retry_delay": timedelta(minutes=2),
    "on_failure_callback": notify_failure,   # called once, after the last retry
}

with DAG(
    dag_id="t7_recsys",
    description="T7 content-based recsys: download, offline eval, build, write ml.recs_u2i + ml.recs_i2i",
    schedule=None,                     # manual: every round needs a fresh build, quota is 10 scores a day
    start_date=datetime(2026, 12, 1),
    catchup=False,
    default_args=DEFAULT_ARGS,
    tags=["t7", "recsys", "mlflow"],
    params={
        "run_name": Param("airflow_v7", type="string", description="model_name in ml.model_runs"),
        "refresh_data": Param(True, type="boolean", description="download the newest round into data/cache"),
        "write": Param(False, type="boolean", description="write both tables to the DB under one run_id"),
        "score": Param(False, type="boolean", description="also call eval.score_run (10 a day!)"),
    },
) as dag:
    check_db = BashOperator(task_id="check_db", bash_command=f"{PY} src.download --check")

    download = BashOperator(
        task_id="download",
        bash_command=f"{{% if params.refresh_data %}}{PY} src.download{{% else %}}echo 'using data/cache'{{% endif %}}",
    )

    offline_eval = BashOperator(
        task_id="offline_eval",
        bash_command=f"{PY} src.evaluate --mlflow --quiet",
        env=MLFLOW_ENV, append_env=True,
    )

    build = BashOperator(
        task_id="build",
        bash_command=f"{PY} src.recommend --run-name {{{{ params.run_name }}}} --dry-run --mlflow --save-csv {CSV}",
        env=MLFLOW_ENV, append_env=True,
    )

    write_gate = ShortCircuitOperator(
        task_id="write_gate",
        python_callable=lambda **ctx: bool(ctx["params"]["write"]),
    )

    write_run = BashOperator(
        task_id="write_run",
        bash_command=(f"{PY} src.recommend --run-name {{{{ params.run_name }}}} --from-csv {CSV} --mlflow"
                      "{% if params.score %} --score{% endif %}"),
        env=MLFLOW_ENV, append_env=True,
        retries=0,                     # not idempotent: a retry could write twice / spend a score
    )

    check_db >> download >> offline_eval >> build >> write_gate >> write_run
