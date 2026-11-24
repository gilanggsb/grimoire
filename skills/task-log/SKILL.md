---
name: task-log
description: Task progress tracking and cross-session resume via a per-repo PROGRESS.md. Use when doing a multi-step task, resuming in a new session, or handing off to another agent. Not for project context (see context-keeper), code quality rules (see code-rules), or one-off questions.
license: MIT
metadata:
  version: "0.3.0"
---

# Task Log

Project and user instructions override this skill. Roles: tracker (writes PROGRESS.md), resumer (reads it first), maintainer (prunes it).

## When to track

SHOULD track multi-step work, investigated bug fixes, refactors, and any task that might span sessions. MAY skip trivial one-action tasks. When in doubt, track. Tracking does not mean writing every action: see rule 11.

## Rules

1. Resume protocol (MUST): If PROGRESS.md has an active task, read it before any work. Do not redo completed steps. If it does not match the current request, follow rule 9.
2. One active task (MUST): at most one. A second task goes through rule 9 first.
3. Recording (MUST): use the template in `references/template.md`.
4. Files changed: do not list them. The diff shows them.
5. Active position (MUST): the active task is at the top, below the config header. Done tasks follow, newest first.
6. Completing (MUST): when all steps are done, move the entry to done with a one-line summary and a completion timestamp.
7. Abandoned tasks: a task stays active until the user closes it. The agent MUST NOT auto-close a task.
8. Stale decisions: past decisions inform but do not constrain. If one seems wrong now, flag it and ask.
9. Conflict (MUST): if the active task does not match the current work, ask the user: (a) archive the old entry as abandoned and start fresh, (b) continue it, (c) replace it. Never silently overwrite. Details in `references/maintenance.md`.
10. Overlap: progress entries hold the "evidence" from the `code-rules` skill. Apply that skill when the task involves code.
11. Token budget (MUST): write PROGRESS.md only at step boundaries (step done, decision made, blocker hit, session end), not after every command. Log only key commands and results. Active Log max 10 lines: condense the oldest into one summary line. One line per item, no emoji, no decoration. Default `max-completed` is 5.

## Configuration

Config priority (MUST): If `.grimoire/grimoire-settings.json` has a `skills.task-log` object, its fields override the defaults. The PROGRESS.md header overrides it. User instructions override everything. Fields: `git`, `max-completed`, `prune-to`. Defaults: `references/maintenance.md`. Header example: `references/template.md`.

## Reference files

Read each file only at the step that needs it:

- `references/template.md`: when you create or update a progress entry.
- `references/maintenance.md`: when Done entries exceed max-completed, the Log exceeds 10 lines, or you need to prune, archive, handle a conflict, or change config.
