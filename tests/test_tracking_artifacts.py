"""Every MLflow run keeps config.yaml and the CSVs it made (src/tracking.py), checked with a fake mlflow."""
import sys
import types
from contextlib import contextmanager
from pathlib import Path

import pandas as pd
import pytest
import yaml

from src import evaluate, recommend, tracking


class ArtifactMlflow(types.ModuleType):
    """Records what each run logged: {"<folder>/<file>": file text}."""

    def __init__(self):
        super().__init__("mlflow")
        self.files = {}

    def set_tracking_uri(self, uri): pass
    def set_experiment(self, name): pass
    def log_params(self, d): pass
    def log_metrics(self, d, step=None): pass
    def set_tags(self, d): pass

    @contextmanager
    def start_run(self, run_name=None, tags=None, nested=False):
        yield types.SimpleNamespace(info=types.SimpleNamespace(run_id="r1"))

    def log_artifact(self, path, artifact_path=None):
        key = f"{artifact_path}/{Path(path).name}" if artifact_path else Path(path).name
        self.files[key] = Path(path).read_text(encoding="utf-8")


@pytest.fixture
def fake(monkeypatch):
    m = ArtifactMlflow()
    monkeypatch.setitem(sys.modules, "mlflow", m)
    monkeypatch.setattr(tracking, "_reachable", lambda uri: True)
    monkeypatch.delenv("T7_PIPELINE_RUN", raising=False)
    return m


def test_build_logs_config_and_tables(fake, tmp_path):
    recommend.main(["--run-name", "t", "--source", "synthetic", "--dry-run", "--mlflow",
                    "--set", "u2i.w_pop=0.25", "--save-csv", str(tmp_path)])
    cfg = yaml.safe_load(fake.files["config.yaml"])
    assert cfg["u2i"]["w_pop"] == 0.25                      # the config actually used, override included
    for f in ("user_recommendations.csv", "similar_items.csv", "meta.json"):
        assert fake.files[f"submission/{f}"] == (tmp_path / f).read_text(encoding="utf-8")


def test_build_without_save_csv_still_logs_tables(fake):
    recommend.main(["--run-name", "t", "--source", "synthetic", "--dry-run", "--mlflow"])
    u2i = pd.read_csv(pd.io.common.StringIO(fake.files["submission/user_recommendations.csv"]))
    assert {"user_id", "product_id"} <= set(u2i.columns) and len(u2i) > 0
    assert "submission/similar_items.csv" in fake.files


def test_evaluate_logs_config_and_results(fake, tmp_path):
    evaluate.main(["--source", "synthetic", "--quiet", "--mlflow", "--out", str(tmp_path / "res.csv")])
    assert "u2i" in yaml.safe_load(fake.files["config.yaml"])
    df = pd.read_csv(pd.io.common.StringIO(fake.files["offline_results.csv"]))
    assert len(df) == 1 and "score" in df.columns


def test_artifact_failure_is_not_fatal(fake, monkeypatch):
    def boom(*a, **k): raise OSError("disk full")
    monkeypatch.setattr(fake, "log_artifact", boom)
    with tracking.mlflow_run("x", True) as run:
        run.config({"a": 1})
        run.table(pd.DataFrame({"a": [1]}), "t.csv")


def test_off_run_logs_nothing():
    run = tracking._Run()
    run.config({"a": 1})
    run.table(pd.DataFrame({"a": [1]}), "t.csv")
