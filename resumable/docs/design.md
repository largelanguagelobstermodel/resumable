# Design notes

## Goal

Give agent authors a dead-simple way to survive process death without forcing them into a particular framework.

## Decisions

1. **File-based by default**  
   SQLite or Redis can be added later. A single JSON file is enough for most local agents and is trivial to inspect.

2. **Atomic writes**  
   Write to a temporary file then `os.replace`. This prevents a crash from leaving a half-written checkpoint.

3. **User-owned data**  
   The library never interprets the contents of `state.data`. You decide what belongs there (memory, plan, tool results, etc.).

4. **No background magic**  
   Saving only happens when you call `update()` / `save()` or when `auto_save=True` on those methods. Predictable.

## Non-goals

- Distributed checkpointing
- Multi-agent orchestration
- LLM provider integrations
- Automatic retry / backoff logic

Those belong in higher-level systems. This library only solves “don’t lose my place”.
