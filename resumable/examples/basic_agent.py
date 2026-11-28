"""Minimal example of a resumable agent loop.

Run it, kill it mid-way (Ctrl+C), then run it again — it continues
from the last saved step.
"""

from __future__ import annotations

import time
from resumable import Checkpoint


def main() -> None:
    cp = Checkpoint("runs/basic-agent.json")

    state = cp.state
    print(f"Resuming from step {state.step}")

    # Simulate a multi-step agent
    total_steps = 10

    while state.step < total_steps:
        current = state.step + 1
        print(f"  → working on step {current}/{total_steps} ...")

        # Fake work
        time.sleep(0.8)

        # Persist progress
        cp.update(
            last_action=f"processed item {current}",
            progress=f"{current}/{total_steps}",
        )

        state = cp.state
        print(f"    saved (step={state.step})")

    print("\nAgent finished.")
    print("Final state:", state.data)


if __name__ == "__main__":
    main()
