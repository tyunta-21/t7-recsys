"""Model Registry shelf (src/tracking.py _promote): every evaluate launch adds a version, the alias
"champion" moves only to a better offline score. Checked with a fake mlflow, no server needed."""
import sys
import types
from contextlib import contextmanager
from pathlib import Path

import pytest

from src import evaluate, tracking


class FakeClient:
    def __init__(self, shelf):
        self.s = shelf

    def get_registered_model(self, name):
        if name not in self.s["models"]:
            raise KeyError(name)

    def create_registered_model(self, name, description=None):
        self.s["models"][name] = []

    def create_model_version(self, name, source, run_id, tags):
        mv = types.SimpleNamespace(version=len(self.s["models"][name]) + 1, source=source, run_id=run_id, tags=tags)
        self.s["models"][name].append(mv)
        return mv

    def get_model_version_by_alias(self, name, alias):
        if alias not in self.s["aliases"]:
            raise KeyError(alias)
        return self.s["models"][name][self.s["aliases"][alias] - 1]

    def set_registered_model_alias(self, name, alias, version):
        self.s["aliases"][alias] = int(version)


class RegistryMlflow(types.ModuleType):
    def __init__(self):
        super().__init__("mlflow")
        self.shelf = {"models": {}, "aliases": {}}
        self.files, self.run_tags, self.n = {}, {}, 0
        self.tracking = types.SimpleNamespace(MlflowClient=lambda: FakeClient(self.shelf))

    def set_tracking_uri(self, uri): pass
    def set_experiment(self, name): pass
    def log_params(self, d): pass
    def log_metrics(self, d, step=None): pass
    def set_tags(self, d): self.run_tags.update(d)
    def log_artifact(self, path, artifact_path=None):
        path = Path(path)
        self.files[f"{artifact_path}/{path.name}" if artifact_path else path.name] = path.read_text(encoding="utf-8")

    def active_run(self):
        return types.SimpleNamespace(info=types.SimpleNamespace(run_id=f"r{self.n}", artifact_uri=f"art/r{self.n}"))

    @contextmanager
    def start_run(self, run_name=None, tags=None, nested=False):
        if not nested:
            self.n += 1
        yield self.active_run()


@pytest.fixture
def fake(monkeypatch):
    m = RegistryMlflow()
    monkeypatch.setitem(sys.modules, "mlflow", m)
    monkeypatch.setattr(tracking, "_reachable", lambda uri: True)
    monkeypatch.delenv("T7_PIPELINE_RUN", raising=False)
    return m


def test_champion_moves_only_to_a_better_score(fake):
    run = tracking._Run(fake)
    first = run.register({"u2i": {"w_pop": 0.3}}, {"score": 0.10}, {"round_id": 51})
    assert first["champion"] and first["previous"] is None
    worse = run.register({"u2i": {"w_pop": 0.9}}, {"score": 0.08}, {"round_id": 51})
    assert not worse["champion"] and fake.shelf["aliases"]["champion"] == 1
    better = run.register({"u2i": {"w_pop": 0.5}}, {"score": 0.12}, {"round_id": 51})
    assert better["champion"] and better["previous"]["version"] == "1"
    assert fake.shelf["aliases"]["champion"] == 3
    assert [v.tags["score"] for v in fake.shelf["models"]["t7-recsys"]] == ["0.1", "0.08", "0.12"]
    assert "w_pop: 0.5" in fake.files["model/config.yaml"]


def test_registry_error_never_breaks_the_run(fake, capsys):
    fake.tracking = types.SimpleNamespace(MlflowClient=lambda: (_ for _ in ()).throw(RuntimeError("no registry")))
    assert tracking._Run(fake).register({}, {"score": 0.1}) is None
    assert "not registered" in capsys.readouterr().out
    assert tracking._Run().register({}, {"score": 0.1}) is None          # tracking off: nothing to do


def test_evaluate_grid_registers_the_best_variant(fake, tmp_path):
    evaluate.main(["--source", "synthetic", "--quiet", "--mlflow", "--out", str(tmp_path / "r.csv"),
                   "--grid", "u2i.w_pop=0,0.3"])
    (mv,) = fake.shelf["models"]["t7-recsys"]
    assert mv.source == "art/r1/model" and fake.shelf["aliases"]["champion"] == 1
    assert mv.tags["overrides"] in ("u2i.w_pop=0", "u2i.w_pop=0.3") and mv.tags["source"] == "synthetic"
    assert "model/metrics.json" in fake.files and fake.run_tags["champion"] == "true"


def test_no_register_flag(fake, tmp_path):
    evaluate.main(["--source", "synthetic", "--quiet", "--mlflow", "--no-register", "--out", str(tmp_path / "r.csv")])
    assert fake.shelf["models"] == {}
