---
name: grimoire
description: Shared coding rules, planning, task tracking, and project setup. Use when writing, changing, or reviewing code, fixing a bug, reviewing a diff, or writing acceptance criteria (code-rules); when planning a feature or multi-step change, breaking work into tasks, or executing a saved plan (plan); when a multi-step task needs .grimoire/progress.md, a resume in a new session, or a hand-off to another agent (task-log); or when the user invokes grimoire or project setup (init). Not for answering questions, explaining code, one-off questions, or non-code writing.
license: MIT
metadata:
  version: "0.6.1"
---

# Grimoire

Project and user instructions override this skill.

## Commands

| Command | What it does | Read first |
|---|---|---|
| `code-rules` | Rules for planning, writing, and reviewing code. | `references/code-rules.md` |
| `plan` | Size the work, pick an approach, and write verifiable tasks; execute a saved plan. | `references/plan.md` |
| `task-log` | Track multi-step work in .grimoire/progress.md for resume and hand-off. | `references/task-log.md` |
| `init` | Create `.grimoire/grimoire-settings.json` in the project root. | `references/settings.md` |
| `clean` | List `draft`, `replaced`, and `abandoned` plans; delete only after confirmation. | `references/clean.md` |

## Routing

- `/grimoire` with no argument: list the commands and their purpose. Run none of them.
- `/grimoire <command>`: run that command.
- Explicit-only: `clean` runs only on explicit invocation, never in auto mode.
- No explicit call (auto mode): pick by task.
  - Coding work: `code-rules`.
  - Work that spans sessions or areas, has a design choice, or needs approval: `plan` first, then `code-rules`. Smaller multi-step work stays in `code-rules` (Planner role).
  - Multi-step task, resume in a new session, or hand-off to another agent: `task-log`.
  - Several can apply. Then apply each.
- Any task that changes code, in any mode: also run `code-rules`, whatever command was called.

## Reference files

Load a file only at its step.

- Read `references/code-rules.md` when you run `code-rules`.
- Read `references/code-rules-edge-cases.md` when you plan a task and set edge cases.
- Read `references/code-rules-review-checklist.md` when you review a diff.
- Read `references/plan.md` when you run `plan`.
- Read `references/plan-template.md` when you write a plan file.
- Read `references/plan-execute.md` when you implement or resume a plan file.
- Read `references/task-log.md` when you run `task-log`.
- Read `references/task-log-template.md` when you write or update a .grimoire/progress.md entry.
- Read `references/task-log-maintenance.md` when you create, locate, prune, archive, or resolve a conflict in .grimoire/progress.md.
- Read `references/settings.md` when you run `init`.
- Read `references/clean.md` when you run `clean`.
