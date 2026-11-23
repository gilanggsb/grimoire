---
name: engineering-standards
description: Coding standards for writing, changing, reviewing, or planning code changes. MUST/SHOULD rules, a reviewer checklist for readability and junior-friendliness, and an edge-case checklist for planning. Use when implementing a task, fixing a bug, reviewing a diff, or writing acceptance criteria for a code task. Not for answering questions, explaining code, or non-code writing.
license: MIT
metadata:
  version: "0.1.0"
---

# Engineering Standards

Project instructions override this skill. Higher-priority user instructions override it too.

## Roles

These are roles, not tool-specific agent names. One agent may hold more than one role.

- **Planner:** decides edge cases and their expected outcomes during planning, and writes them into the task acceptance criteria. Read `references/edge-cases.md` when you plan a task.
- **Implementer:** applies the MUST and SHOULD rules below, and reports evidence and exceptions. Does not invent expected behavior.
- **Coordinator:** runs the project's automated checks before review. A failed check returns the task to the implementer without review.
- **Reviewer:** checks the MUST rules and `references/review-checklist.md`. Read that file when you review a diff. A MUST violation means changes requested. A SHOULD issue is a note only.

## MUST

1. **Scope:** implement the acceptance criteria only. No unrelated changes. Preserve user work.
2. **Behavior:** preserve existing behavior unless the task says otherwise.
3. **Approval-gated changes:** no new dependency, public API change, or data/schema migration without approval in the task contract.
4. **Secrets and privacy:** no secrets in code, logs, errors, or test fixtures. Validate input at trust boundaries. Apply least privilege.
5. **Errors:** no silently swallowed errors. Errors are explicit and actionable. Clean up acquired resources.
6. **Tests:** changed behavior has a test. A bug fix has a test that fails before the fix. Tests are deterministic.
7. **Edge cases:** every edge case listed in the task has an expected outcome and a test. If expected behavior is unknown, stop and ask. Do not invent it.
8. **Automated checks:** the project's formatter, linter, and type check pass. They run before review.
9. **No obvious waste:** no N+1 queries, no nested loops over large data when a lookup works, no repeated allocation or I/O in hot paths.
10. **Clean diff:** no debug code, dead code, commented-out code, or TODO without context. Update relevant documentation.
11. **Evidence:** report commands run, results, and checks not run. Never claim a check passed without output.

## SHOULD

- Match the surrounding code: naming, structure, comment density, and idiom.
- Prefer the simplest solution. No speculative abstraction. Reuse existing patterns when justified.
- Comments explain why, not what.
- Retries only when safe and bounded.

## Performance

- Default: readability wins over micro-optimization.
- Optimize beyond the MUST "no obvious waste" rule only when the task states a performance or size budget.
- Every optimization claim needs before/after numbers. Do not present estimates as facts.

## Reference files

Read each file only at the step that needs it:

- `references/edge-cases.md`: when you plan a task and write acceptance criteria.
- `references/review-checklist.md`: when you review a diff.
