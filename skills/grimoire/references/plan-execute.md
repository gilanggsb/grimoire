# Plan: Execute

Apply `code-rules` to every task. Unreachable user: follow `references/plan.md`.

## Start or resume

1. Run `grep -nE '^### \[' <plan>` for task status, then read the plan's header (all above `## Tasks`) and only the task you run next. Read another task when you need its interface or result; read the whole plan only to re-plan or finish.
2. If the plan is `draft`, show it and wait for approval.
3. Branch, always: before the first task run `git switch -c <Branch from plan>` from the current branch. One branch per plan; tasks never get their own. If the user chose a worktree, create it first and branch inside it. Dirty tree, not counting this plan and `.grimoire/progress.md`: stop and ask. Never push or merge. Skip branching only if the user says so. On resume, keep the existing branch and worktree.
4. Set `status: in-progress` before the first task.

## Task loop

1. Take the next task whose `Waits on` tasks are done and that no `Open` item blocks (ask the user to settle it first). Implement only what it names. One task at a time unless all hold: `Waits on: none`, no shared file, and the user allows several agents. If `[ ]` tasks remain and none is runnable, stop, set `status: blocked`, and name the tasks waiting on each other.
2. Check names: search the repo (grep) for every existing path and `path:symbol` the task names. Missing: never invent it; mark `[!]`, set `status: blocked`, and report.
3. Test first: write the test, run it, and see it fail. Then implement, run it, and see it pass. Record the failing and passing runs as evidence. For a doc-only task with no fitting unit test, the Verify check command serves as the test.
4. A task is done only when its Verify check passes, with the command and its output as evidence. Then mark its heading `[x]` in the plan and make one commit with only that task's files plus the plan and progress files (unless git-ignored), subject `T<n>: <summary>`. A task you stopped gets `[!]`. Do not tick it anywhere else.
5. Go on. Do not check in between tasks unless a rule below says so.

Contract (MUST): a task's Interface, Reuses, Test, and Verify lines bind you. Never delete, weaken, or rewrite a test or a Verify expected result to make it pass, in the loop, a Ruling, or a Re-plan, without the user's approval. Unreachable user: mark the task `[!]`, set `status: blocked`, and report.

## Rulings

Decide a plan gap, conflict, or ambiguity yourself when the choice is reversible and inside the plan's scope. Record it under Decisions in `.grimoire/progress.md`, in the plan's Assumptions, and in the final report:

```markdown
- Ruling: <what you decided> - <why> - <cost if wrong> (<YYYY-MM-DD>)
```

Stop and ask instead when the choice changes a contract line, the goal, or the scope, needs an approval-gated change from `code-rules` (dependency, public API, migration), or cannot be undone.

## Abort

When the user stops the plan for good: set `status: abandoned` with a one-line reason and stop. Leave branch, commits, and worktree as they are - no reset, delete, or force - and ask whether to keep or drop them. Close the `task-log` entry with "abandoned at T<n>"; never close it on your own.

## Re-plan

Stop and revise the plan when any of these happens:

- A task fails verification 3 times.
- A discovered fact breaks an assumption in the plan.
- The work grows a size (see `references/plan.md`).

Edit only the affected tasks and mark them `(revised)`; the Contract rule still holds. Keep task IDs; a new task takes the next unused ID. Show the user the change. Large changes: wait for approval again. Set Updated to the current time on every plan change.

## Finish

1. Rerun the Verify command of every `[x]` task and compare with its expected result; a mismatch sets it back to `[ ]` and resumes the loop. A separate reviewer, if any, runs this step. Then run the project's full checks and the review in `code-rules`.
2. Learn: if the work taught something non-obvious, durable, and costly to forget, add a test that fails on that mistake. If no test can hold it, propose one line for the project's agent instructions file and wait for approval. Otherwise write nothing.
3. Set `status: done`; auto-prune per `references/plan.md`.
4. Move the `task-log` entry to Done. If the plan names a `Previous phase`, write `**Next phase:** <this plan path>` into that plan.
5. Final report has the `code-rules` evidence and the decisions made alone with reasons (the Rulings).
6. Next phase: if `Next phase` names a plan file, start a `task-log` entry for it and run it from Start or resume. Else, if `Later phases` remain: with `Next phase by: self`, plan the next phase per `references/plan.md` and go on; otherwise stop and report `Next: plan phase <n>`, and never write that phase yourself.
