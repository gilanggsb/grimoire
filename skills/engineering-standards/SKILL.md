---
name: engineering-standards
description: Coding standards for writing, changing, reviewing, or planning code changes. MUST/SHOULD rules, a reviewer checklist for readability and junior-friendliness, and an edge-case checklist for planning. Use when implementing a task, fixing a bug, reviewing a diff, or writing acceptance criteria for a code task. Not for answering questions, explaining code, or non-code writing.
license: MIT
metadata:
  version: "0.1.1"
---

# Engineering Standards

Project and user instructions override this skill.

## Roles

One agent may hold several roles.

- **Planner:** sets edge cases and expected outcomes in the acceptance criteria. Read `references/edge-cases.md` when you plan a task.
- **Implementer:** applies MUST and SHOULD rules; reports evidence and exceptions; never invents expected behavior.
- **Coordinator:** runs automated checks before review; a failed check returns the task to the implementer unreviewed.
- **Reviewer:** checks MUST rules and `references/review-checklist.md` (read it when you review a diff). MUST violation = changes requested. SHOULD issue = note only.

## MUST

1. **Scope:** implement the acceptance criteria only. No unrelated changes. Preserve user work.
2. **Behavior:** preserve existing behavior unless the task says otherwise.
3. **Approval-gated changes:** no new dependency, public API change, or data/schema migration without approval in the task contract.
4. **Secrets and privacy:** no secrets in code, logs, errors, or test fixtures. Validate input at trust boundaries. Apply least privilege.
5. **Errors:** no silently swallowed errors. Errors are explicit and actionable. Clean up acquired resources.
6. **Tests:** changed behavior has a test. A bug fix has a test that fails before the fix. Tests are deterministic.
7. **Edge cases:** every edge case listed in the task has an expected outcome and a test. If expected behavior is unknown, stop and ask.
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

- Readability wins over micro-optimization.
- Go beyond the MUST "No obvious waste" rule only when the task states a performance or size budget.
- Every optimization claim needs before/after numbers. No estimates as facts.

## Reference files

- `references/edge-cases.md`: when you plan a task and write acceptance criteria.
- `references/review-checklist.md`: when you review a diff.
