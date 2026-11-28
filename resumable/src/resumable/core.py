"""Core checkpointing logic."""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class AgentState(BaseModel):
    """Generic agent state container.

    Put whatever your agent needs in `data`.
    The library only manages the wrapper (step, timestamps, version).
    """

    step: int = 0
    data: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    version: str = "0.1.0"
    meta: dict[str, Any] = Field(default_factory=dict)

    def bump(self) -> None:
        """Increment step and refresh updated_at."""
        self.step += 1
        self.updated_at = datetime.now(timezone.utc)


class Checkpoint:
    """Manages loading and saving of AgentState to a file."""

    def __init__(self, path: str | Path, *, auto_save: bool = True):
        self.path = Path(path)
        self.auto_save = auto_save
        self._state: Optional[AgentState] = None

    @property
    def state(self) -> AgentState:
        if self._state is None:
            self._state = self.load()
        return self._state

    def load(self) -> AgentState:
        if self.path.exists():
            raw = self.path.read_text(encoding="utf-8")
            data = json.loads(raw)
            self._state = AgentState.model_validate(data)
        else:
            self._state = AgentState()
        return self._state

    def save(self, state: Optional[AgentState] = None) -> None:
        if state is not None:
            self._state = state
        if self._state is None:
            return

        self._state.updated_at = datetime.now(timezone.utc)

        # Atomic write
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(self._state.model_dump_json(indent=2))
            os.replace(tmp, self.path)
        except Exception:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise

    def update(self, **kwargs: Any) -> AgentState:
        """Convenience: update data fields and optionally auto-save."""
        state = self.state
        state.data.update(kwargs)
        state.bump()
        if self.auto_save:
            self.save()
        return state

    def set_data(self, data: dict[str, Any]) -> AgentState:
        state = self.state
        state.data = data
        state.bump()
        if self.auto_save:
            self.save()
        return state

    def clear(self) -> None:
        if self.path.exists():
            self.path.unlink()
        self._state = AgentState()


def save_checkpoint(path: str | Path, state: AgentState) -> None:
    """One-shot save."""
    Checkpoint(path).save(state)


def load_checkpoint(path: str | Path) -> AgentState:
    """One-shot load. Returns empty state if file does not exist."""
    return Checkpoint(path).load()


def checkpoint(
    path: str | Path,
    *,
    auto_save: bool = True,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Decorator that injects a Checkpoint into the function.

    Example:
        @checkpoint("runs/my-agent.json")
        def run_agent(cp: Checkpoint):
            state = cp.state
            # ... do work ...
            cp.update(last_result="done")
    """

    def decorator(fn: Callable[..., T]) -> Callable[..., T]:
        def wrapper(*args: Any, **kwargs: Any) -> T:
            cp = Checkpoint(path, auto_save=auto_save)
            # Inject as first arg if the function expects it
            return fn(cp, *args, **kwargs)

        wrapper.__name__ = fn.__name__
        wrapper.__doc__ = fn.__doc__
        return wrapper

    return decorator
