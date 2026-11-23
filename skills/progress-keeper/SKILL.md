---
name: progress-keeper
description: Task progress tracking and cross-session resume via a per-repo PROGRESS.md. Rules for when to record progress, what to record, how to resume in a new session, and when to prune old entries. Use when implementing a multi-step task, resuming work in a new session, handing off to another agent, or auditing what was done (progress, tracking, session, handoff, continuity). Not for project-level context or knowledge capture (see context-keeper), code quality rules (see engineering-standards), or one-off questions.
license: MIT
metadata:
  version: "0.1.1"
---

# Progress Keeper

Project and user instructions override this skill.

## Roles

- **Tracker**: records progress during execution and writes PROGRESS.md.
- **Resumer**: reads PROGRESS.md at session start and understands the state before acting.
- **Maintainer**: prunes or summarizes completed entries and keeps the file small.

## When to track

SHOULD track multi-step implementations, bug fixes with investigation, refactors, and any task that spans or might span sessions. MAY skip trivial single-action tasks (typo, one-line change). Judge the complexity yourself. When in doubt, track.

## Rules

1. Resume protocol (MUST): If PROGRESS.md exists and has an active task, read it before starting any work. Do not redo completed steps. If the active task does not match the current request, follow rule 9.
2. One active task (MUST): PROGRESS.md holds at most one active task. A second task goes through rule 9 first.
3. Recording (MUST): Each entry uses the template in `references/template.md`. Required fields: timestamp, goal, steps (planned vs done, checkboxes), decisions with rationale, blockers and open questions, key commands run and results.
4. Files changed: do not list changed files in PROGRESS.md. The diff shows them.
5. Active position (MUST): the active task section is always at the top, below the config header. Completed tasks follow, newest first.
6. Completing (MUST): when all steps are done, move the entry from active to completed. Add a one-line summary and a completion timestamp.
7. Abandoned tasks: a task stays active until the user explicitly closes it. The agent MUST NOT auto-close a task.
8. Stale decisions: past decisions inform but do not constrain new sessions. If one seems wrong for the current context, flag it and ask.
9. Conflict (MUST): if PROGRESS.md has an active task that does not match the current work (for example another agent or session wrote it), ask the user with exactly these options: (a) archive the old entry as abandoned and start fresh, (b) continue it, (c) replace it. Never silently overwrite. Details in `references/maintenance.md`.
10. Overlap: progress entries are where the engineering-standards "evidence" rule gets recorded persistently. Apply the `engineering-standards` skill when the task involves code.
11. Token budget (MUST): short entries, one line per log line, no emoji, no decoration. Prune (see maintenance) keeps the file bounded.

## Configuration

Config is a YAML-style comment header at the top of PROGRESS.md:

```text
<!-- progress-keeper
git: true
max-completed: 20
prune-to: summary
-->
```

- `git`: `true` (default) means the file is committed. `false` means add PROGRESS.md to `.gitignore`.
- `max-completed`: default 20. Completed entries kept before auto-prune.
- `prune-to`: `summary` (default) turns old entries into one-line summaries. `delete` removes them.

If no header exists, defaults apply. Create the header on first use.

## Reference files

Read each file only at the step that needs it:

- `references/template.md`: when you create or update a progress entry.
- `references/maintenance.md`: when PROGRESS.md exceeds max-completed, or when you need to prune, archive, or handle a conflict.
