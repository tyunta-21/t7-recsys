"""MLflow runs of one pipeline launch share a parent run (src/tracking.py), with a fake mlflow, no server."""
import sys
import types
from contextlib import contextmanager

import pytest

from src import tracking


class FakeMlflow(types.ModuleType):
    """Just enough of mlflow: an in-memory store of runs {run_id: {"name", "tags", "status"}}."""

    def __init__(self):
        super().__init__("mlflow")
        self.runs = {}
        store = self

        class Client:
            def search_runs(self, exp_ids, filter_string, max_results):
                pid = filter_string.split("'")[1]
                hits = [r for r in store.runs.values()
                        if r["tags"].get("pipeline_run_id") == pid and r["tags"].get("pipeline_role") == "parent"]
                return [types.SimpleNamespace(info=types.SimpleNamespace(run_id=r["id"])) for r in hits]

            def create_run(self, exp_id, run_name, tags):
                return store._new(run_name, tags)

            def update_run(self, run_id, status):
                store.runs[run_id]["status"] = status

            def set_terminated(self, run_id, status):
                store.runs[run_id]["status"] = status

        self.tracking = types.SimpleNamespace(MlflowClient=Client)

    def _new(self, name, tags):
        rid = f"r{len(self.runs)}"
        self.runs[rid] = {"id": rid, "name": name, "tags": dict(tags or {}), "status": "RUNNING"}
        return types.SimpleNamespace(info=types.SimpleNamespace(run_id=rid))

    def set_tracking_uri(self, uri): pass
    def set_experiment(self, name): pass
    def get_experiment_by_name(self, name): return types.SimpleNamespace(experiment_id="1")

    @contextmanager
    def start_run(self, run_name, tags=None):
        r = self._new(run_name, tags)
        yield r
        self.runs[r.info.run_id]["status"] = "FINISHED"

    def by_name(self, name):
        return next(r for r in self.runs.values() if r["name"] == name)


@pytest.fixture
def fake(monkeypatch):
    m = FakeMlflow()
    monkeypatch.setitem(sys.modules, "mlflow", m)
    monkeypatch.setattr(tracking, "_reachable", lambda uri: True)
    monkeypatch.delenv("MLFLOW_STRICT", raising=False)
    return m


def test_without_pipeline_id_runs_stay_top_level(fake, monkeypatch):
    monkeypatch.delenv("T7_PIPELINE_RUN", raising=False)
    with tracking.mlflow_run("v7", enabled=True) as run:
        assert run.on
    assert list(fake.runs.values()) == [dict(id="r0", name="v7", tags={}, status="FINISHED")]


def test_one_dag_run_is_one_tree(fake, monkeypatch):
    monkeypatch.setenv("T7_PIPELINE_RUN", "manual__2026-12-14T10:00:00+00:00")
    monkeypatch.setenv("T7_PIPELINE_NAME", "airflow_v7")
    for step in ("offline_eval", "airflow_v7", "airflow_v7-write"):   # three Airflow tasks, three processes
        with tracking.mlflow_run(step, enabled=True):
            pass
    parents = [r for r in fake.runs.values() if r["tags"].get("pipeline_role") == "parent"]
    assert len(parents) == 1 and parents[0]["name"] == "airflow_v7 (pipeline)"
    assert parents[0]["status"] == "FINISHED"
    for step in ("offline_eval", "airflow_v7", "airflow_v7-write"):
        tags = fake.by_name(step)["tags"]
        assert tags["mlflow.parentRunId"] == parents[0]["id"]
        assert tags["pipeline_run_id"] == "manual__2026-12-14T10:00:00+00:00"


def test_two_dag_runs_get_two_parents(fake, monkeypatch):
    for pid in ("run_a", "run_b"):
        monkeypatch.setenv("T7_PIPELINE_RUN", pid)
        with tracking.mlflow_run("offline_eval", enabled=True):
            pass
    assert sum(r["tags"].get("pipeline_role") == "parent" for r in fake.runs.values()) == 2


def test_failed_step_marks_parent_failed(fake, monkeypatch):
    monkeypatch.setenv("T7_PIPELINE_RUN", "run_a")
    with pytest.raises(ValueError):
        with tracking.mlflow_run("build", enabled=True):
            raise ValueError("boom")
    assert fake.by_name("run_a (pipeline)")["status"] == "FAILED"


def test_broken_parent_lookup(fake, monkeypatch):
    monkeypatch.setenv("T7_PIPELINE_RUN", "run_a")
    monkeypatch.setattr(tracking, "_pipeline_parent", lambda *a: (_ for _ in ()).throw(RuntimeError("db down")))
    with tracking.mlflow_run("build", enabled=True):          # default: still logs, just not nested
        pass
    assert fake.by_name("build")["tags"] == {"pipeline_run_id": "run_a"}
    monkeypatch.setenv("MLFLOW_STRICT", "1")
    with pytest.raises(tracking.MlflowUnavailable):
        with tracking.mlflow_run("build", enabled=True):
            pass
