"""resumable — Make any agent resumable.

Tiny library that snapshots agent state to disk so long-running or fragile
agents can pick up exactly where they left off after a crash, restart, or
manual stop.
"""

__version__ = "0.1.0"
__all__ = [
    "Checkpoint",
    "AgentState",
    "checkpoint",
    "load_checkpoint",
    "save_checkpoint",
]

from .core import Checkpoint, AgentState, checkpoint, load_checkpoint, save_checkpoint
