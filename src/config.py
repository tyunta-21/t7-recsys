"""config.yaml loading with `--set a.b=value` overrides."""
from __future__ import annotations

import copy
from pathlib import Path

import yaml


def load_config(path: str = "config.yaml", overrides: list[str] | None = None) -> dict:
    cfg = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return apply_overrides(cfg, overrides or [])


def apply_overrides(cfg: dict, overrides: list[str]) -> dict:
    cfg = copy.deepcopy(cfg)
    for item in overrides:
        key, _, raw = item.partition("=")
        node = cfg
        *path, last = key.strip().split(".")
        for p in path:
            node = node.setdefault(p, {})
        node[last] = yaml.safe_load(raw)
    return cfg
