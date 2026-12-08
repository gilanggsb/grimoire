# Self-Learn Entry Template

File header (once):

```markdown
# Learnings

Project lessons for agents. Instructions in AGENTS.md win over these. Max 30 entries.
```

Entry:

```markdown
## L07 Use the test DB fixture, not the real engine
scope: tests/**
rule: Get DB sessions from the `db_session` fixture; never import `engine` in tests.
why: The real engine points at the dev DB; tests pass locally and corrupt shared data.
check: ! grep -rn "import engine" tests/
```

## Fields

- ID (MUST): `L` + number, never reused. Next ID = highest ever used + 1.
- Title (MUST): one line, imperative, max 60 chars.
- `scope` (MUST): comma-separated path globs (`src/api/**`) or area tags (`build`, `tests`, `review`, `release`). Use `*` only for repo-wide rules, rarely.
- `rule` (MUST): one sentence, what to do. Concrete names, not general advice.
- `why` (MUST): one sentence, what goes wrong otherwise. Lets a future agent judge edge cases.
- `check` (MAY): one command or pattern that proves the rule was followed. Must be safe, read-only, and fast. Omit if no cheap check exists.

## Limits

- Max 5 lines per entry. No examples, logs, or code blocks inside entries.
- One rule per entry. Split a rule that needs "and".
- Entries in ID order. No usage data here: counts live in the stats file.
