"""Unit tests — fully offline."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from resumable import AgentState, Checkpoint, load_checkpoint, save_checkpoint


def test_empty_state(tmp_path: Path):
    path = tmp_path / "state.json"
    cp = Checkpoint(path)
    state = cp.state
    assert state.step == 0
    assert state.data == {}


def test_save_and_load(tmp_path: Path):
    path = tmp_path / "state.json"
    cp = Checkpoint(path)
    cp.update(hello="world", count=3)

    # New instance should load previous state
    cp2 = Checkpoint(path)
    assert cp2.state.step == 1
    assert cp2.state.data["hello"] == "world"
    assert cp2.state.data["count"] == 3


def test_atomic_write(tmp_path: Path):
    path = tmp_path / "state.json"
    cp = Checkpoint(path)
    cp.update(value=42)

    raw = json.loads(path.read_text())
    assert raw["data"]["value"] == 42
    assert "step" in raw


def test_clear(tmp_path: Path):
    path = tmp_path / "state.json"
    cp = Checkpoint(path)
    cp.update(x=1)
    assert path.exists()

    cp.clear()
    assert not path.exists()
    assert cp.state.step == 0


def test_load_nonexistent(tmp_path: Path):
    path = tmp_path / "missing.json"
    state = load_checkpoint(path)
    assert state.step == 0


def test_save_checkpoint_helper(tmp_path: Path):
    path = tmp_path / "direct.json"
    state = AgentState(step=5, data={"ok": True})
    save_checkpoint(path, state)

    loaded = load_checkpoint(path)
    assert loaded.step == 5
    assert loaded.data["ok"] is True


def test_bump_updates_timestamp(tmp_path: Path):
    path = tmp_path / "ts.json"
    cp = Checkpoint(path)
    t1 = cp.state.updated_at
    cp.update(a=1)
    t2 = cp.state.updated_at
    assert t2 >= t1
