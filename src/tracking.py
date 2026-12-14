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
"""
from __future__ import annotations

import os
from contextlib import contextmanager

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

    def artifact(self, path):
        if self.on and os.path.exists(path):
            try:
                if os.path.isdir(path):
                    self.mlflow.log_artifacts(str(path))
                else:
                    self.mlflow.log_artifact(str(path))
            except Exception as e:  # noqa: BLE001  artifacts are a bonus, never fatal
                print(f"mlflow: artifact {path} not saved ({e})")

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
    with mlflow.start_run(run_name=run_name) as r:
        print(f"mlflow: run {r.info.run_id} in experiment '{experiment}' at {uri}")
        yield _Run(mlflow)
