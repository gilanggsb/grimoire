# Review Checklist

Use this when you review a diff. Check concrete signals, not "is it readable?".

## Tests (read first)

- [ ] Each changed behavior has a test that would fail if that behavior broke: expected values come from the spec, not recomputed the way the code does; mocks replace only outside systems. A fail is a MUST 6 fail.
- [ ] No weakened check (skipped or loosened test, lowered threshold, new suppression, hook bypass) without approval. A fail is a MUST 8 fail.

## Readability and junior-friendliness

The first five items check MUST 12 on added or changed code: a fail is a MUST fail.

- [ ] Each function or component has one job. A name that needs "and" means it should be split.
- [ ] Nesting depth is about 3 levels or less. Guard clauses are used where they help.
- [ ] Size: within the project's lint limits, or else a function under about 50 lines and a file under about 300.
- [ ] UI: no long component that mixes several parts; UI repeated a second time is one shared component.
- [ ] UI layers: a UI component holds no API call, business rule, or data transform; those sit in the project's service, hook, or store layer.
- [ ] Names describe content. No uncommon abbreviations. No magic numbers.
- [ ] No "clever" code (dense one-liners, tricks) when a plain version is equally fast.
- [ ] Non-obvious code has a comment that explains why.
- [ ] **Junior test:** a junior developer could change this code safely without asking. Name every part that fails this test.
- [ ] **Senior test:** a senior engineer would not call it overcomplicated (200 lines that could be 50 fail).

## UI

If the diff changes UI files, also run the `grimoire-ui` review if installed and add its findings.

## Performance

If the diff touches a network or file call, query, loop over data, list, listener, timer, cache, queue, or job, apply `grimoire-perf` check mode if installed (MUST 14).

## Security

If the diff touches authentication, authorization, input handling, dependencies, or deploy config, end the review with one line offering the `grimoire-security` skill. Do not run it unasked.

## MUST rules

Check each MUST rule in code-rules.md. The report names each unused function in touched files, or says none; a missing Dead code line is a MUST 11 fail.

## Verdict

- Any MUST item fails: changes requested. List each issue with file and line.
- Only SHOULD or checklist notes: approved, with notes.
