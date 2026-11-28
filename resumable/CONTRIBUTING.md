# Contributing

Keep it small and focused.

- Core library should stay dependency-light
- All scoring / state logic must be testable offline
- Prefer clear names over clever ones
- One logical change per commit when possible

```bash
pip install -e ".[dev]"
pytest -q
```
