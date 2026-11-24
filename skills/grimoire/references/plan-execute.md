# Plan: Execute

Project and user instructions override these rules. Apply `code-rules` to every task.

## Start or resume

1. Read the plan file and `.grimoire/progress.md`. Resume at the first unchecked Step. Never redo a checked one.
2. If the plan is `draft`, show it and wait for approval.

## Task loop

1. Take the next task. Implement only what it names.
2. Run its Verify check. Show the output. A task is done only when the check passes.
3. Tick its Step in `.grimoire/progress.md`. Update the log only at task boundaries.
4. Go to the next task. Do not stop to check in between tasks unless a rule below says so.

## Rulings

A plan gap, conflict, or ambiguity is yours to decide when the choice is reversible and stays inside the plan's scope. Record it under Decisions in `.grimoire/progress.md`:

```markdown
- Ruling: <what you decided> - <why> - <cost if wrong> (<YYYY-MM-DD>)
```

A deviation without a recorded ruling is a decision made in secret.

Stop and ask instead when the choice changes the goal or scope, needs an approval-gated change from `code-rules` (dependency, public API, migration), or cannot be undone.

## Re-plan

Stop and revise the plan when any of these happens:

- A task fails its check twice for a design reason, not a typo.
- A discovered fact breaks an assumption in the plan.
- The work grows a size (see `references/plan.md`).

Edit only the affected tasks, mark them `(revised)`, and show the user the change. Large changes: wait for approval again.

## Finish

1. Run the project's full checks and the review in `code-rules`. Show the output.
2. Set the plan to `status: done` and prune plans beyond the limit in `references/plan.md`.
3. Move the `task-log` entry to Done.
