# resumable

**Make any agent resumable.**

Tiny Python library that snapshots agent state to disk.  
If the process crashes, you kill it, or the machine restarts — the agent continues exactly where it left off.

No framework lock-in. No database required. Just a file.

---

## Why this exists

Long-running agents die.

You lose the step counter, the intermediate results, the plan, the tool outputs.  
Most people either:

- rebuild everything in memory every time, or  
- bolt on a heavy orchestration system.

`resumable` gives you a 30-line solution that works with whatever agent loop you already have.

---

## Install

```bash
pip install -e .
# or later: pip install resumable
```

---

## Quick start

```python
from resumable import Checkpoint

cp = Checkpoint("runs/my-agent.json")

state = cp.state
print(f"Resuming from step {state.step}")

# your agent logic
while state.step < 20:
    # ... do work ...
    cp.update(
        last_tool_result="...",
        current_plan=["step a", "step b"],
    )
    state = cp.state
```

Kill the process at any time. Run it again — it continues from the last saved step.

### Decorator style

```python
from resumable import checkpoint, Checkpoint

@checkpoint("runs/agent.json")
def run(cp: Checkpoint):
    state = cp.state
    # ...
    cp.update(status="done")
```

---

## What gets saved

```json
{
  "step": 7,
  "data": {
    "last_tool_result": "...",
    "current_plan": ["..."],
    "memory": ["..."]
  },
  "created_at": "2026-11-28T...",
  "updated_at": "2026-11-28T...",
  "version": "0.1.0",
  "meta": {}
}
```

You put whatever you want inside `data`. The library only manages the wrapper.

---

## Features

| Feature | Detail |
|--------|--------|
| Atomic writes | Uses temp file + replace so a crash mid-write never corrupts the checkpoint |
| Zero dependencies beyond pydantic | Lightweight |
| Fully offline tests | No network, no LLM calls required to test |
| Decorator + manual API | Use whichever style fits your loop |
| Human-readable JSON | Easy to inspect and debug |

---

## Examples

See the `examples/` folder:

- `basic_agent.py` — plain loop that survives Ctrl+C
- `decorator_style.py` — same idea with the decorator

```bash
python examples/basic_agent.py
# Ctrl+C after a few steps, then run it again
```

---

## API

### `Checkpoint(path, auto_save=True)`

- `.state` → current `AgentState`
- `.update(**kwargs)` → merge into `data`, bump step, save
- `.set_data(dict)` → replace `data`
- `.save()` / `.load()` / `.clear()`

### Helpers

- `save_checkpoint(path, state)`
- `load_checkpoint(path)`
- `@checkpoint(path)` decorator

---

## Design notes

- State is just JSON on disk. You can open it, edit it, or delete it.
- No background threads, no watchers, no magic.
- Designed to be embedded inside larger agent systems, not replace them.

---

## Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
```

---

## License

MIT
