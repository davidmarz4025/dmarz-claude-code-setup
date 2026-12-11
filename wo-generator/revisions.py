"""Daily revision logic: detect BOM lines added since a car's last issued WO.

State is a JSON map of car -> the line keys last issued. On a daily run we pull the
current BOM, diff against state, and reissue only cars with new lines, highlighting
the additions and replacing the prior file.
"""
from __future__ import annotations

import json
from pathlib import Path

import config
from datasource import BomLine


def _state_path() -> Path:
    config.STATE_DIR.mkdir(parents=True, exist_ok=True)
    return config.STATE_DIR / "issued_lines.json"


def load_state() -> dict[str, set[str]]:
    p = _state_path()
    if not p.exists():
        return {}
    return {car: set(keys) for car, keys in json.loads(p.read_text()).items()}


def save_state(state: dict[str, set[str]]) -> None:
    serializable = {car: sorted(keys) for car, keys in state.items()}
    _state_path().write_text(json.dumps(serializable, indent=2))


def new_lines(car: str, current: list[BomLine], state: dict[str, set[str]]) -> set[str]:
    seen = state.get(car, set())
    return {ln.key for ln in current if ln.key not in seen}
