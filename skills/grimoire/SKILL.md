---
name: grimoire
description: Shared coding rules, task tracking, and project setup, run as /grimoire <sub-command>. Use when writing, changing, reviewing, or planning code, fixing a bug, reviewing a diff, or writing acceptance criteria (code-rules); when a multi-step task needs .grimoire/progress.md, a resume in a new session, or a hand-off to another agent (task-log); or when the user says /grimoire, /grimoire <sub-command>, or /grimoire init. Not for answering questions, explaining code, one-off questions, or non-code writing.
license: MIT
metadata:
  version: "0.2.1"
---

# Grimoire

Project and user instructions override this skill.

## Commands

| Command | What it does | Read first |
|---|---|---|
| `code-rules` | Rules for planning, writing, and reviewing code. | `references/code-rules.md` |
| `task-log` | Track multi-step work in .grimoire/progress.md for resume and hand-off. | `references/task-log.md` |
| `init` | Create `.grimoire/grimoire-settings.json` in the project root. | `references/settings.md` |

## Routing

- `/grimoire` with no argument: list the three commands and their purpose. Run none of them.
- `/grimoire <command>`: run that command.
- No explicit call (auto mode): pick by task.
  - Coding work: `code-rules`.
  - Multi-step task, resume in a new session, or hand-off to another agent: `task-log`.
  - Both can apply. Then apply both.

## Reference files

Load a file only at its step.

- Read `references/code-rules.md` when you run `code-rules`.
- Read `references/code-rules-edge-cases.md` when you plan a task and set edge cases.
- Read `references/code-rules-review-checklist.md` when you review a diff.
- Read `references/task-log.md` when you run `task-log`.
- Read `references/task-log-template.md` when you write or update a .grimoire/progress.md entry.
- Read `references/task-log-maintenance.md` when you prune, archive, or resolve a conflict in .grimoire/progress.md.
- Read `references/settings.md` when you run `init`.
