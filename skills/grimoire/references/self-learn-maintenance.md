# Self-Learn: Maintenance

Read this file to write stats, run list / forget / review, prune, or promote.

## Setup

- First save: create `.grimoire/learnings.md` with the header from `references/self-learn-template.md`.
- Add `.grimoire/learnings-stats.md` to `.gitignore` if it is not ignored yet. Stats are personal; lessons are shared.

## Stats file

One line per applied ID, no other text:

```text
L07 2026-12-07 4 1
```

Fields: ID, last used (YYYY-MM-DD), uses, check failures.

- Write once (MUST), at the end of the task, for the IDs you applied. One edit: update existing lines, append new ones. Never write mid-task. Never write for entries you only read.
- If the file is missing, create it. Counts start from zero; that is fine.
- Max 30 lines. Drop lines whose ID no longer exists in learnings.md.
- On `forget <ID>`, delete its stats line too.

## list

Print one line per entry: `ID  title  [scope]`, plus `uses / last used` from stats when present. No other output.

## forget <ID>

Show the entry, ask once, then delete it from learnings.md and its stats line. Never reuse the ID.

## review

Run when the user asks, or propose it when learnings.md passes 30 entries. Show every change first; apply only what the user approves.

1. Stale: an entry whose rule no longer matches the code (renamed path, removed tool). Propose forget or edit.
2. Merge: two entries with the same scope and overlapping rules. Propose one merged entry with the lower ID.
3. Prune (when over 30): rank by last used (oldest first), then uses (lowest first). Entries with no stats line count as never used, but keep entries saved in the last 30 days. Propose the bottom entries until the count is 30.
4. Promote: an entry with 5+ uses or 1+ check failure is stable. Propose moving its rule into AGENTS.md (or the project's coding rules), then delete the entry and its stats line. A lesson in AGENTS.md is loaded every time and needs no recall.

Keep the review message short: one line per proposal, `ID action reason`.
