"""Optional MLflow tracking. Turned on with --mlflow (or MLFLOW_TRACKING_URI in the environment).

Without mlflow installed, or when the server cannot be reached, every call is a no-op and the run
goes on as before: tracking must never break a submission.

Strict mode, MLFLOW_STRICT=1 (set by airflow/docker-compose.yaml): with --mlflow, a missing mlflow
or an unreachable server raises instead, so the Airflow task fails, retries and alerts rather than
silently losing the logs. Has no effect without --mlflow.

    pip install mlflow                       # or use the server from airflow/docker-compose.yaml
    python -m src.recommend --run-name v7 --dry-run --mlflow
    python -m src.evaluate --mlflow
Server address: MLFLOW_TRACKING_URI, default http://localhost:5000.

One pipeline = one group of runs. When T7_PIPELINE_RUN is set (Airflow sets it to the DAG run_id), every
run is tagged pipeline_run_id=<that id> and is nested under one parent run "<T7_PIPELINE_NAME> (pipeline)",
created by the first step and found again by the next ones. So offline_eval, build and write show up as
one tree in the MLflow UI, and `tags.pipeline_run_id = '...'` finds the whole launch. Without the variable
nothing changes: a plain top-level run, as before.

What a run keeps as files (artifacts), so any launch can be opened later and checked:
config.yaml (the config actually used, after --set overrides), and for recommend the submitted tables in
submission/ (user_recommendations.csv, similar_items.csv, meta.json); for evaluate offline_results.csv.
"""
from __future__ import annotations

import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

DEFAULT_URI = "http://localhost:5000"
EXPERIMENT = "t7-recsys"


def flatten(d: dict, prefix: str = "") -> dict:
    """{'u2i': {'w_pop': 0.3}} -> {'u2i.w_pop': 0.3}; lists become strings."""
    out = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flatten(v, key + "."))
        else:
            out[key] = v if isinstance(v, (int, float, str, bool)) or v is None else str(v)
    return out


class _Run:
    """Thin wrapper; all methods are safe to call when tracking is off."""

    def __init__(self, mlflow=None):
        self.mlflow = mlflow

    @property
    def on(self) -> bool:
        return self.mlflow is not None

    def params(self, d: dict):
        if self.on:
            items = {k: ("" if v is None else v) for k, v in flatten(d).items()}
            keys = list(items)
            for i in range(0, len(keys), 100):   # MLflow takes at most 100 params per call
                self.mlflow.log_params({k: items[k] for k in keys[i:i + 100]})

    def metrics(self, d: dict, step: int | None = None):
        if self.on:
            nums = {k: float(v) for k, v in d.items()
                    if isinstance(v, (int, float)) and not isinstance(v, bool) and v == v}
            if nums:
                self.mlflow.log_metrics(nums, step=step)

    def tags(self, d: dict):
        if self.on:
            self.mlflow.set_tags({k: str(v) for k, v in d.items() if v is not None})

    def artifact(self, path, folder: str | None = None):
        """Log a file (or a folder's files) as an artifact, under `folder` in the run if given."""
        if self.on and os.path.exists(path):
            try:
                if os.path.isdir(path):
                    self.mlflow.log_artifacts(str(path), artifact_path=folder)
                else:
                    self.mlflow.log_artifact(str(path), artifact_path=folder)
            except Exception as e:  # noqa: BLE001  artifacts are a bonus, never fatal
                print(f"mlflow: artifact {path} not saved ({e})")

    def _write_and_log(self, name: str, write, folder: str | None = None):
        if not self.on:
            return
        try:
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / name
                write(path)
                self.artifact(path, folder)
        except Exception as e:  # noqa: BLE001
            print(f"mlflow: artifact {name} not saved ({e})")

    def config(self, cfg: dict, name: str = "config.yaml"):
        """Save the config this run actually used (overrides applied) as config.yaml."""
        import yaml
        plain = json.loads(json.dumps(cfg, default=str))   # numpy / Path values -> plain YAML
        self._write_and_log(name, lambda p: p.write_text(
            yaml.safe_dump(plain, sort_keys=False, allow_unicode=True), encoding="utf-8"))

    def table(self, df, name: str, folder: str | None = None):
        """Save a DataFrame as a CSV artifact."""
        self._write_and_log(name, lambda p: df.to_csv(p, index=False), folder)

    @contextmanager
    def child(self, name: str):
        if not self.on:
            yield _Run()
            return
        with self.mlflow.start_run(run_name=name, nested=True):
            yield self


class MlflowUnavailable(RuntimeError):
    """Raised in strict mode (MLFLOW_STRICT=1) when tracking was asked for but cannot work."""


def strict() -> bool:
    return os.getenv("MLFLOW_STRICT", "").strip().lower() in ("1", "true", "yes")


def _off(reason: str):
    if strict():
        raise MlflowUnavailable(f"mlflow: {reason} and MLFLOW_STRICT=1, stopping")
    print(f"mlflow: {reason}, tracking is off")


def _reachable(uri: str) -> bool:
    if not uri.startswith("http"):
        return True                                  # file / sqlite store
    import urllib.request
    try:
        urllib.request.urlopen(uri.rstrip("/") + "/health", timeout=3)
        return True
    except Exception:  # noqa: BLE001
        return False


PIPELINE_TAG = "pipeline_run_id"
ROLE_TAG = "pipeline_role"


def pipeline_id() -> str | None:
    return os.getenv("T7_PIPELINE_RUN", "").strip() or None


def _pipeline_parent(mlflow, experiment: str, pid: str) -> str:
    """run_id of the parent run for pipeline `pid`: found by tag, or created by the first step."""
    client = mlflow.tracking.MlflowClient()
    exp = mlflow.get_experiment_by_name(experiment)
    quoted = pid.replace("'", "\\'")
    found = client.search_runs([exp.experiment_id], max_results=1,
                               filter_string=f"tags.{PIPELINE_TAG} = '{quoted}' and tags.{ROLE_TAG} = 'parent'")
    if found:
        return found[0].info.run_id
    name = os.getenv("T7_PIPELINE_NAME", "").strip() or pid
    run = client.create_run(exp.experiment_id, run_name=f"{name} (pipeline)",
                            tags={PIPELINE_TAG: pid, ROLE_TAG: "parent"})
    return run.info.run_id


@contextmanager
def _in_pipeline(mlflow, experiment: str, pid: str | None):
    """Yields start_run tags that hang the run under the pipeline parent; keeps the parent's status current."""
    if not pid:
        yield {}
        return
    try:
        parent = _pipeline_parent(mlflow, experiment, pid)
        client = mlflow.tracking.MlflowClient()
        client.update_run(parent, status="RUNNING")
    except Exception as e:  # noqa: BLE001
        if strict():
            raise MlflowUnavailable(f"mlflow: pipeline parent run failed ({e}) and MLFLOW_STRICT=1") from e
        print(f"mlflow: pipeline parent run failed ({e}), logging a separate run")
        yield {PIPELINE_TAG: pid}
        return
    print(f"mlflow: pipeline {pid} -> parent run {parent}")
    status = "FAILED"
    try:
        yield {PIPELINE_TAG: pid, ROLE_TAG: "step", "mlflow.parentRunId": parent}
        status = "FINISHED"
    finally:
        try:
            client.set_terminated(parent, status=status)
        except Exception as e:  # noqa: BLE001  the step itself already ran
            print(f"mlflow: parent status not updated ({e})")


@contextmanager
def mlflow_run(run_name: str, enabled: bool, experiment: str = EXPERIMENT):
    """Yields a _Run. Off (no-op) unless enabled and mlflow works."""
    if not enabled:
        yield _Run()
        return
    try:
        import mlflow
    except ImportError:
        _off("not installed (pip install mlflow)")
        yield _Run()
        return
    uri = os.getenv("MLFLOW_TRACKING_URI", DEFAULT_URI)
    if not _reachable(uri):
        _off(f"server {uri} is not reachable")
        yield _Run()
        return
    mlflow.set_tracking_uri(uri)
    mlflow.set_experiment(experiment)
    with _in_pipeline(mlflow, experiment, pipeline_id()) as tags:
        with mlflow.start_run(run_name=run_name, tags=tags or None) as r:
            print(f"mlflow: run {r.info.run_id} in experiment '{experiment}' at {uri}")
            yield _Run(mlflow)
