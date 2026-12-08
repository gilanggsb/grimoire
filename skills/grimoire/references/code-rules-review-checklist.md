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

## MUST rules

Check each MUST rule in code-rules.md.

## Verdict

- Any MUST item fails: changes requested. List each issue with file and line.
- Only SHOULD or checklist notes: approved, with notes.
