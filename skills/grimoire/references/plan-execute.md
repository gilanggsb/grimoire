# Plan: Execute

Project and user instructions override these rules. Apply `code-rules` to every task.

## Start or resume

1. Read the plan file, then resume per `task-log` rule 1.
2. If the plan is `draft`, show it and wait for approval.

## Task loop

1. Take the next task whose `Waits on` tasks are done. Implement only what it names.
2. A task is done only when its Verify check passes, with evidence per `code-rules`.
3. Tick its Step per `task-log`.
4. Go on. Do not check in between tasks unless a rule below says so.

## Rulings

Decide a plan gap, conflict, or ambiguity yourself when the choice is reversible and inside the plan's scope. Record it under Decisions in `.grimoire/progress.md`:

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

Edit only the affected tasks and mark them `(revised)`. Keep task IDs; a new task takes the next unused ID. Show the user the change. Large changes: wait for approval again.

## Finish

1. Run the project's full checks and the review in `code-rules`.
2. Learn: if the work taught something non-obvious, durable, and costly to forget, add a test that fails on that mistake. If no test can hold it, propose one line for the project's agent instructions file and wait for approval. Otherwise write nothing.
3. Set the plan to `status: done` and prune plans beyond the limit in `references/plan.md`.
4. Move the `task-log` entry to Done.
