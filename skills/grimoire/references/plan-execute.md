# Plan: Execute

Project and user instructions override these rules. Apply `code-rules` to every task.

Approval waits: if the user cannot be reached, decide and record per `references/plan.md`.

## Start or resume

1. Read the plan file, then resume per `task-log` rule 1.
2. If the plan is `draft`, show it and wait for approval.
3. Branch, always: before the first task, run `git switch -c <Branch from plan>` from the current branch. If the working tree is not clean, stop and ask the user. If the user cannot be reached, do not proceed; record it and report it as blocked. Never push or merge. Skip branching only if the user says so. On resume, stay on the existing branch.

## Task loop

1. Take the next task whose `Waits on` tasks are done. Implement only what it names.
2. Test first: write the test, run it, and see it fail. Then implement, run it, and see it pass. Record the failing and passing runs as evidence. For a doc-only task with no fitting unit test, the Verify check command serves as the test.
3. A task is done only when its Verify check passes, with evidence per `code-rules`.
4. Tick its Step per `task-log`.
5. Go on. Do not check in between tasks unless a rule below says so.

## Rulings

Decide a plan gap, conflict, or ambiguity yourself when the choice is reversible and inside the plan's scope. Record it under Decisions in `.grimoire/progress.md`, in the plan's Assumptions, and in the final report:

```markdown
- Ruling: <what you decided> - <why> - <cost if wrong> (<YYYY-MM-DD>)
```

A deviation without a recorded ruling is a decision made in secret.

Stop and ask instead when the choice changes the goal or scope, needs an approval-gated change from `code-rules` (dependency, public API, migration), or cannot be undone. If the user cannot be reached, do not do it. Record it and report it as blocked.

## Re-plan

Stop and revise the plan when any of these happens:

- A task fails its check twice for a design reason, not a typo.
- A discovered fact breaks an assumption in the plan.
- The work grows a size (see `references/plan.md`).

Edit only the affected tasks and mark them `(revised)`. Keep task IDs; a new task takes the next unused ID. Show the user the change. Large changes: wait for approval again. Set Updated to the current time on every plan change.

## Finish

1. Run the project's full checks and the review in `code-rules`.
2. Learn: if the work taught something non-obvious, durable, and costly to forget, add a test that fails on that mistake. If no test can hold it, propose one line for the project's agent instructions file and wait for approval. Otherwise write nothing.
3. Set the plan to `status: done` and prune plans beyond the limit in `references/plan.md`.
4. Move the `task-log` entry to Done.
5. Final report lists: commands run with results, Not run: <list with reason, or none>, and decisions made alone with reasons (the Rulings).
