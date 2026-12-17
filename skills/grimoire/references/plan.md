# Plan

Extends the Planner role in `code-rules`; does not repeat it.
Running or resuming a saved plan: read `references/plan-execute.md`.

Do steps 1-6 in order. Skip a step only where it says so. Each step ends by writing its `Output` line in your reply.

## 1. Size the work

Take the first row that matches; the user can override.

| Size | Rule | Output |
|---|---|---|
| Split | Two or more parts that each ship and test alone, and each is Large. | One plan file per phase, linked by `Previous phase` and `Next phase`. `Next phase by: self`: detail only the current phase, later phases one line each. `planner` (default): write every phase file now; one approval sets them all to `approved`. |
| Large | Any of: more than 3 files or 5 steps; work continues in a later session; 2 or more reasonable designs; a new dependency, public API change, or migration. | Plan file from `references/plan-template.md`. |
| Small | One session, up to 3 files and 5 steps, one obvious design. | User called `plan`: short plan file, skip step 3. Else: inline "step -> verify: check" lines before the first edit; stop using this file. |
| Trivial | One file, and the request states the exact change. | No plan, unless the user asks for one. Stop using this file. |

If the work grows mid-task, stop, say so, and step up a size.
Output: `Size: <size> - <rule>`.

## 2. Look before you ask

- Read the code, docs, and `.grimoire/progress.md` first. Never ask what the repo can answer.
- Read the body of each existing function the change will call or change.
- If the goal or its reason is unclear, ask that first; the reason settles small choices.
- Ask only questions whose answer changes the plan. One question per message (grill mode: up to 3), specific to this project.
- Unreachable user, or told to decide alone: decide each question yourself and record it with its reason in `Assumptions` (in the final report when there is no plan file). Not yours to decide: a new dependency, public API change, migration, or deleting data or history goes on the `Open` line and its task waits. A dirty tree (changes not yours, besides the plan and progress files): `status: blocked`, implement nothing, report.
- Say every default you fill in, so the user can reject it.

Output: `Reuses: <functions>` and your questions, or `Assumptions: <list>`.

## 3. Approaches

List 2 or 3 ways to build it, one line of trade-off each, and recommend one with the reason. The user picks before you write the plan (unreachable: you pick, per step 2). If only one reasonable way exists, say so and skip this step.

If 2 or more open decisions could still change the plan, add one line (alone if you skipped this step): "Want me to grill you deeper on this?" On yes, or when asked to grill, read `references/grill.md`. No offer to an unreachable user or one who said decide alone.
Output: `Approach: <choice> - <reason>`.

## 4. Write tasks

- A task is the smallest unit with its own test and a deliverable a reviewer could reject on its own. Fold setup, config, and docs into the task that needs them.
- Each task names its files, its interface (signature or contract), the test that proves it, and its check: "task -> verify: command -> expected result". Name existing code as `path:symbol`.
- Write decisions (signatures, test names, assertions), not function bodies.
- Give each task a stable ID (T1, T2, ...). Never renumber; a new task takes the next unused ID.
- Set Created and Updated to the current time.
- Order tasks so each leaves the project working and testable. Name dependencies with `Waits on`. Run one task at a time unless all three hold: `Waits on: none`, no shared file, and the user allows several agents.
- Name any approval-gated change (new dependency, public API, migration) in the task that needs it.
- Reuses: each existing function the task calls, with the edge it must survive (rounding, empty, zero, boundary). If it already breaks a requirement, the task adds a failing test first, then the fix.
- Security: for a new or changed path for auth, sessions, tokens, money, uploads, permissions, crypto, trust-boundary input, or an outside integration, name up to 3 risks in `Security`, each with its covering task and test. Repo and docs first, then at most one web search round for facts that move (CVE, protocol change), with no project names, internal paths, hosts, or credentials in queries. Else `Security: none: <reason>`.
- UI work: add a first task that runs `ui-design` build steps 1-3 (find or write DESIGN.md) before any UI task.
- Edge cases: read `references/code-rules-edge-cases.md`; each case gets an expected outcome and a test.

Output: the task list.

## 5. Self-review before you show it

Fix each failed item inline. Do not re-review.

1. Coverage: every requirement maps to a task. Add a task for each gap.
2. Decisions: the implementer can write each task without choosing a name, type, or behavior you left open.
3. Names: types, signatures, and paths match across tasks, and each existing `path:symbol` is in the repo.
4. Risks: each function in `Reuses`, and each failure most likely to bite, has a test in some task.
5. Length: each task about 8 lines or less; cut the rest.
6. Dependencies: every `Waits on` ID exists, and no two tasks wait on each other.

Output: `Self-review: 6/6` or the items you fixed.

## 6. Save, approve, hand off

- Save first (MUST): write the plan file with `status: draft` and confirm it exists. A plan only in chat or in a tool's own plan mode does not count. Then show its path and a short summary. No code edit before this.
- Read-only mode: show the plan, then save the file as your first write, before any code edit.
- Approval covers only what the user saw. Wait for approval before you implement, then set `status: approved`. Unreachable: set `status: approved` yourself and say so in `Assumptions`.
- Large and Split: ask approval and the worktree choice in one question - approve, and work in a separate worktree or on a branch here? Unreachable: use this checkout.
- Approving the plan also approves its `Commits` line: one local commit per task on the plan's branch. Do not ask again or leave tasks uncommitted. Push and merge stay forbidden.
- Before the first task (MUST): read `references/plan-execute.md`.
- Start a `task-log` entry with `**Plan:**` and `**Next:**` lines and no Steps: task status lives only in the plan. Do not copy plan text into `.grimoire/progress.md`.

Output: `Plan: <path> (status: <status>)`.

## Plan files

- Path: `.grimoire/plans/YYYYMMDD-NN-<slug>.md`. NN is the count of files with today's prefix + 1 (01, 02, ...); advance past used IDs. Never reuse IDs. Create the folder if missing.
- Keep a plan under about 150 lines. Larger means split into phases.
- A plan file gets committed: no tokens, keys, credentials, or internal hosts.
- Status values: `references/plan-template.md`.
- Keep at most 5 `done` plans. When over, delete the oldest first and log each by name in `.grimoire/progress.md`.

## Clean

Run only when explicitly invoked.

1. List each plan in `.grimoire/plans/` with path, status, and title. None: say so and stop.
2. Ask which files to delete. Never delete without explicit confirmation.
3. Delete only confirmed files and log each deletion in `.grimoire/progress.md`. Only excess `done` plans may be auto-pruned, no other status.
