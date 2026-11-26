# Review Checklist

Use this when you review a diff. Check concrete signals, not "is it readable?".

## Readability and junior-friendliness

- [ ] Each function has one job. A name that needs "and" means it should be split.
- [ ] Nesting depth is about 3 levels or less. Guard clauses are used where they help.
- [ ] Names describe content. No uncommon abbreviations. No magic numbers.
- [ ] No "clever" code (dense one-liners, tricks) when a plain version is equally fast.
- [ ] Non-obvious code has a comment that explains why.
- [ ] **Junior test:** a junior developer could change this code safely without asking. Name every part that fails this test.
- [ ] **Senior test:** a senior engineer would not call it overcomplicated (200 lines that could be 50 fail).

## MUST rules (from code-rules.md)

- [ ] Every changed line traces to the acceptance criteria. No adjacent refactor, reformat, or pre-existing dead code removed.
- [ ] Existing behavior is preserved, or the change is in the task.
- [ ] No unapproved dependency, public API change, or migration.
- [ ] No secrets in code, logs, errors, or fixtures.
- [ ] No swallowed errors. Resources are cleaned up.
- [ ] Changed behavior has a test. A bug fix has a test that fails before the fix.
- [ ] Every listed edge case has an expected outcome and a test.
- [ ] Automated checks passed, with output.
- [ ] No obvious waste (N+1, nested loops over large data, repeated I/O in hot paths).
- [ ] No added debug code, dead code, commented-out code, or TODO without context.
- [ ] The report lists commands run, results, and Not run: <list with reason, or none>.

## Verdict

- Any MUST item fails: changes requested. List each issue with file and line.
- Only SHOULD or checklist notes: approved, with notes.
