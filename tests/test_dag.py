"""Airflow DAG airflow/dags/t7_recsys.py: it loads, the steps go in the right order, retries and alerts are set.

Needs Airflow itself, which is heavy, so the main `pytest` job skips this file (importorskip) and
the separate CI job `airflow-dag` installs apache-airflow 3.4.0 (same version as airflow/Dockerfile).
Nothing runs for real here: no DB, no MLflow, no bash commands, only the DAG's structure.
"""
from pathlib import Path

import pytest

pytest.importorskip("airflow", minversion="3.0", reason="Airflow is not installed (the repo folder airflow/ is not it); the CI job airflow-dag runs this")

from airflow.dag_processing.dagbag import DagBag  # noqa: E402

from src.alerts import notify_failure  # noqa: E402

DAGS = Path(__file__).resolve().parents[1] / "airflow" / "dags"
ORDER = ["check_db", "download", "offline_eval", "build", "write_gate", "write_run"]


@pytest.fixture(scope="module")
def dag():
    bag = DagBag(dag_folder=str(DAGS))
    assert bag.import_errors == {}, bag.import_errors      # a typo / bad import shows up here
    assert "t7_recsys" in bag.dags
    return bag.dags["t7_recsys"]


def test_tasks_are_a_straight_line_in_order(dag):
    assert sorted(dag.task_ids) == sorted(ORDER)
    for before, after in zip(ORDER, ORDER[1:]):
        assert dag.get_task(before).downstream_task_ids == {after}, f"{before} -> {after}"
    assert dag.get_task("check_db").upstream_task_ids == set()
    assert dag.get_task("write_run").downstream_task_ids == set()


def test_retries_and_failure_alert(dag):
    for task_id in ORDER:
        task = dag.get_task(task_id)
        callbacks = task.on_failure_callback
        callbacks = callbacks if isinstance(callbacks, list) else [callbacks]
        assert notify_failure in callbacks, f"{task_id} has no failure alert"
        if task_id == "write_run":
            assert task.retries == 0                      # not idempotent: never write twice
        else:
            assert task.retries == 2, f"{task_id} retries={task.retries}"
            assert task.retry_delay.total_seconds() == 120


def test_safe_by_default(dag):
    # a plain manual "Trigger" must not write to the DB or spend eval.score_run quota
    assert dag.params["write"] is False and dag.params["score"] is False
    assert dag.schedule is None and dag.catchup is False


def test_mlflow_steps_share_the_pipeline_run(dag):
    for task_id in ("offline_eval", "build", "write_run"):
        task = dag.get_task(task_id)
        assert task.env["T7_PIPELINE_RUN"] == "{{ run_id }}" and task.append_env, task_id
