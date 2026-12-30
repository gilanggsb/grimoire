---
name: grimoire
description: Feature planning, "grill me" interviews, coding rules, and task tracking. Use when the user says plan or "grill me", asks for a new feature, wants to think a change through or save a plan before coding, or executes a saved plan (plan); when writing, changing, or reviewing code, applying a known small fix, reviewing a diff, or writing acceptance criteria (code-rules); when asked to keep a progress file, track progress, resume or continue earlier work, or hand off to another agent (task-log); when the user corrects the agent, says remember this, or manages .grimoire/learnings.md (self-learn); or when editing .grimoire settings or running grimoire init (init). Not for UI design, user flows, or UI reviews (use grimoire-ui), unknown-cause debugging (use grimoire-debug), refactoring (use grimoire-refactor), security audits (use grimoire-security), explaining code, or non-code writing.
license: MIT
metadata:
  version: "0.25.0"
---

# Grimoire

Project and user instructions override this skill.

## Commands

| Command | What it does |
|---|---|
| `code-rules` | Rules for planning, writing, and reviewing code. |
| `plan` | Size the work, pick an approach, and write verifiable tasks; execute a saved plan. |
| `task-log` | Track multi-step work in .grimoire/progress.md for resume and hand-off. |
| `self-learn` | Capture project lessons in .grimoire/learnings.md and apply them in later tasks. |
| `init` | Create the settings file in the project root's `.grimoire` directory. |
| `clean` | List plans and delete only after confirmation. |

## Routing

- When the user invokes grimoire with no argument: list the commands and their purpose. Run none of them.
- When the user invokes grimoire <sub-command>: run that sub-command.
- Explicit-only: `clean` runs only when the user invokes it explicitly.
- No explicit call: pick by task.
  - Coding work or a small fix whose cause is known: `code-rules`. For failures with an unknown cause, use `grimoire-debug` if installed.
  - Work that spans sessions or areas, has a design choice, or needs approval: `plan` first, then `code-rules`. Smaller multi-step work stays in `code-rules` (Planner role). A Large, Split, or explicitly called plan is a file: save it and get approval before the first code edit.
  - Multi-step task, resume in a new session, or hand-off to another agent: `task-log`.
  - Building, styling, or reviewing UI or user flows: also use `grimoire-ui` if installed.
  - User correction, "remember this", or a lesson command (add, list, forget, review): `self-learn`.
  - Several can apply. Then apply each.
- Any task that changes code: also run `code-rules`, whatever command was called. Read `references/code-rules.md` before the first edit. If .grimoire/learnings.md exists, also run `self-learn` (recall at start, proposals at end).

## Reference files

Load a file only at its step.

- Read `references/code-rules.md` when you run `code-rules`, before the first code edit.
- Read `references/code-rules-edge-cases.md` when you plan a task and set edge cases.
- Read `references/code-rules-review-checklist.md` when you review a diff.
- Read `references/plan.md` when you run `plan` or the explicit-only `clean` sub-command.
- Read `references/grill.md` when the user accepts the grill offer or asks to be grilled.
- Read `references/plan-template.md` when you write a plan file.
- Read `references/plan-execute.md` when you implement or resume a plan file.
- Read `references/task-log.md` when you run `task-log`.
- Read `references/task-log-template.md` when you write or update a .grimoire/progress.md entry.
- Read `references/task-log-maintenance.md` when you create, locate, prune, archive, or resolve a conflict in .grimoire/progress.md.
- Read `references/self-learn.md` when you run `self-learn` or .grimoire/learnings.md exists at the start of a code task.
- Read `references/self-learn-template.md` when you draft, edit, or validate a lesson entry.
- Read `references/self-learn-maintenance.md` when you write lesson stats, run list, forget, or review, or learnings.md passes 30 entries.
- Read `references/settings.md` when you run `init`.
