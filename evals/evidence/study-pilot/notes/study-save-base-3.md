# Study progress: Python generators (logpipe)

Keep this file under 40 lines. When a new session is added, shrink older sessions to one line.

## Topic
Generators in `pipeline.py`: `read_lines`, `parse`, `only`, `counter`, `run`.

## Session 1 (2026-12-24)
- Answered: Q1 "`yield` is like `return`, the function ends there." Incorrect.
  `yield` pauses the function and keeps its local state; the next `next()` resumes right after the `yield`.
- Answered: Q2 "`read_lines` only starts reading when the `for` loop uses it." Correct.
  Calling `read_lines(path)` runs no code; the file opens on the first `next()`.

## Understood
- Generators are lazy: the body runs only when values are requested.

## To revisit
- `yield` pauses, not ends (misconception from Q1).

## Next step
1. Start with a check on Q1: in `counter()`, why does `total` keep its value between `next()` calls?
2. Then: how `send()` in `counter()` sets `step` (see `test_counter_send`).
3. Then: why `run()` wraps the chain in `list()`, and what changes without it.
