# Plan Template

Copy into `.grimoire/plans/<NNN>-<slug>.md`. NNN is a 3-digit sequence number. Replace every `<placeholder>`. Drop optional lines that do not apply.

```markdown
<!-- plan
status: draft
phase: <n of m, or 1 of 1>
-->
# Plan: <title>

**Goal:** <one sentence: outcome and why it matters>
**Branch:** feat/<slug>
**Approach:** <chosen option> - <reason>. Rejected: <option> (<reason>)
**Assumptions:** <default you filled in>; <decision made alone, with reason>
**Out of scope:** <what this plan will not do>
**Created:** YYYY-MM-DD HH:MM (timezone)
**Updated:** YYYY-MM-DD HH:MM (timezone)

## Tasks

### T1. <deliverable>

- Waits on: <task IDs, or none>
- Files: <path> (new | edit)
- Interface: <signature, endpoint, or contract>
- Test: <test name>: <assertion>
- Edge cases: <case>: <expected outcome> (or `none: <reason>`)
- Verify: <command> -> <expected result>

### T2. <deliverable>

...

## Review focus

- <risk most likely to bite>: covered by T<n>

## Later phases (optional)

- Phase <n>: <title> - plan it after phase <n-1> ships
```

## Status values

- `draft`: written, not yet approved.
- `approved`: the user approved it; implementation may start.
- `done`: every task verified. Count it toward the 5-plan limit.
- `replaced`: a revised plan superseded it. Never auto-delete it; delete only through the `clean` sub-command after the user confirms.
- `abandoned`: stopped and will not be finished.
