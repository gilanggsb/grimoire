# Review Checklist

Use this when you review a diff. Check concrete signals, not "is it readable?".

## Readability and junior-friendliness

The first four items check MUST 12 on added or changed code: a fail is a MUST fail.

- [ ] Each function or component has one job. A name that needs "and" means it should be split.
- [ ] Nesting depth is about 3 levels or less. Guard clauses are used where they help.
- [ ] Size: within the project's lint limits, or else a function under about 50 lines and a file under about 300.
- [ ] UI: no long component that mixes several parts; UI repeated a second time is one shared component.
- [ ] Names describe content. No uncommon abbreviations. No magic numbers.
- [ ] No "clever" code (dense one-liners, tricks) when a plain version is equally fast.
- [ ] Non-obvious code has a comment that explains why.
- [ ] **Junior test:** a junior developer could change this code safely without asking. Name every part that fails this test.
- [ ] **Senior test:** a senior engineer would not call it overcomplicated (200 lines that could be 50 fail).

## UI

If the diff changes UI files, also run the `ui-design` review and add its findings.

## Security

If the diff touches authentication, authorization, input handling, dependencies, or deploy config, end the review with one line offering the `security-audit` sub-command. Do not run it unasked.

## MUST rules

Check each MUST rule in code-rules.md.

## Verdict

- Any MUST item fails: changes requested. List each issue with file and line.
- Only SHOULD or checklist notes: approved, with notes.
