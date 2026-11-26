# Edge Case Checklist

Use this when you plan a task. Pick only the groups that matter for the domain. Depth follows risk; this is not boilerplate to copy into every task.

For each case you pick, write the expected outcome into the task acceptance criteria. If you do not know the expected outcome, ask the user when reachable. If not, decide per the `plan` reference and record it in the plan's Assumptions and the final report.

## Groups

- **Input:** empty, missing, null, invalid, or wrong type.
- **Limits:** zero, minimum, maximum, overflow, and size limits.
- **Repetition:** duplicate, repeated, and out-of-order operations (idempotency).
- **Failure:** partial failure, timeout, cancellation, and resource cleanup.
- **Concurrency:** races and stale state.
- **Environment:** locale, timezone, encoding, accessibility, and device constraints.

## Output format for the task

```markdown
Edge cases:
- <case>: <expected outcome> (test: <test name or "to add">)
- none: <reason>
```
