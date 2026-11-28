"""Same idea using the @checkpoint decorator."""

from __future__ import annotations

import time
from resumable import Checkpoint, checkpoint


@checkpoint("runs/decorator-agent.json")
def run(cp: Checkpoint) -> None:
    state = cp.state
    print(f"Starting / resuming at step {state.step}")

    for i in range(state.step, 5):
        print(f"  step {i + 1}")
        time.sleep(0.5)
        cp.update(message=f"completed step {i + 1}")

    print("Done.")


if __name__ == "__main__":
    run()
