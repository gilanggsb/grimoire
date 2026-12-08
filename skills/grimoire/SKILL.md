---
name: grimoire
description: Shared coding rules, root-cause debugging, focused planning, task tracking, and Grimoire settings management. Use when writing, changing, or reviewing code, fixing a bug, reviewing a diff, or writing acceptance criteria (code-rules); when debugging a failing test, CI error, crash, or production incident, or finding a bug's root cause (debug); when planning a multi-session or multi-area change, breaking work into tasks, or executing a saved plan (plan); when a multi-step task needs .grimoire/progress.md, a resume in a new session, or a hand-off to another agent (task-log); or when creating or editing .grimoire settings, or the user invokes grimoire init (init). Not for answering questions, explaining code, one-off questions, or non-code writing.
license: MIT
metadata:
  version: "0.10.1"
---

# Grimoire

Project and user instructions override this skill.

## Commands

| Command | What it does |
|---|---|
| `code-rules` | Rules for planning, writing, and reviewing code. |
| `debug` | Find a failure's root cause, make one verified fix, and keep bug cases in `.grimoire/debug/`. |
| `plan` | Size the work, pick an approach, and write verifiable tasks; execute a saved plan. |
| `task-log` | Track multi-step work in .grimoire/progress.md for resume and hand-off. |
| `init` | Create the settings file in the project root's `.grimoire` directory. |
| `clean` | List plans and delete only after confirmation. |

## Routing

- When the user invokes grimoire with no argument: list the commands and their purpose. Run none of them.
- When the user invokes grimoire <sub-command>: run that sub-command.
- Explicit-only: `clean` runs only when the user invokes it explicitly.
- No explicit call: pick by task.
  - Coding work: `code-rules`.
  - A failure whose cause is unknown (failing test, error, crash, incident): `debug`. A small fix with a known cause stays in `code-rules`.
  - Work that spans sessions or areas, has a design choice, or needs approval: `plan` first, then `code-rules`. Smaller multi-step work stays in `code-rules` (Planner role).
  - Multi-step task, resume in a new session, or hand-off to another agent: `task-log`.
  - Several can apply. Then apply each.
- Any task that changes code: also run `code-rules`, whatever command was called.

## Reference files

Load a file only at its step.

- Read `references/code-rules.md` when you run `code-rules`.
- Read `references/code-rules-edge-cases.md` when you plan a task and set edge cases.
- Read `references/code-rules-review-checklist.md` when you review a diff.
- Read `references/debug.md` when you run `debug`.
- Read `references/plan.md` when you run `plan` or the explicit-only `clean` sub-command.
- Read `references/plan-template.md` when you write a plan file.
- Read `references/plan-execute.md` when you implement or resume a plan file.
- Read `references/task-log.md` when you run `task-log`.
- Read `references/task-log-template.md` when you write or update a .grimoire/progress.md entry.
- Read `references/task-log-maintenance.md` when you create, locate, prune, archive, or resolve a conflict in .grimoire/progress.md.
- Read `references/settings.md` when you run `init`.
