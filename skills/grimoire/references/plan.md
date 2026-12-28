# Plan

Extends the Planner role in `code-rules` (assumptions, readings, push back, verify checks); does not repeat it.
Running or resuming a saved plan: read `references/plan-execute.md`.

## 1. Size the work

Pick the smallest size that fits and say it; the user can override.

| Size | When | Output |
|---|---|---|
| Trivial | One obvious change; the request holds everything. | No plan, unless the user asks for one. Stop using this file. |
| Small | One session, one area, about 5 steps or fewer. | User called `plan`: short plan file, skip step 3. Else: inline "step -> verify" list per `code-rules`; stop using this file. |
| Large | Several sessions or areas, a design choice, or approval-gated work. | Plan file from `references/plan-template.md`. |
| Split | Independent subsystems. | One plan per phase. Plan only the current phase in detail; list later phases in one line each. |

If the work grows mid-task, stop, say so, and step up a size.

## 2. Look before you ask

- Read the code, docs, and `.grimoire/progress.md` first. Never ask what the repo can answer.
- If the goal or its reason is unclear, ask that first. The reason settles the small choices the user never mentions.
- Ask only questions whose answer changes the plan. One question per message (grill mode: up to 3), specific to this project.
- Unreachable user, or told to decide alone: wait for approval only when the call is critical, hard to reverse, still `draft`, or the tree is dirty; then set `status: blocked`, implement nothing, and report.
- Otherwise decide, weighing all aspects, and record the reason in `Assumptions` (in the final report when there is no plan file).
- Say every default you fill in. A default the user never saw is one they could not reject.

## 3. Approaches

List 2 or 3 ways to build it, one line of trade-off each, and recommend one with the reason. The user picks before you write the plan (unreachable: the rule above). If only one reasonable way exists, say so and skip this step.

If 2 or more open decisions could still change the plan, add one line to that message, or send it alone if you skipped this step: "Want me to grill you deeper on this?" On yes, or when the user asks to be grilled, read `references/grill.md`. No offer when the user is unreachable or told you to decide alone.

## 4. Write tasks

- A task is the smallest unit with its own test and a deliverable a reviewer could reject on its own. Fold setup, config, and docs into the task that needs them.
- Each task names its files, its interface (signature or contract), the test that proves it, and its check: "task -> verify: command -> expected result".
- Write decisions, not code: signatures, test names, assertions. No function bodies.
- Give each task a stable ID (T1, T2, ...). Never renumber; a new task takes the next unused ID.
- Set Created and Updated to the current time.
- Order tasks so each one leaves the project working and testable. Name dependencies with `Waits on`; a task with none may ship separately. Run one task at a time unless all three hold: `Waits on: none`, no shared file, and the user allows several agents.
- Name any approval-gated change (new dependency, public API, migration) in the task that needs it. For a new dependency, record the `code-rules` MUST 13 check and the pinned version. No step pipes a download into a shell.
- Security: if the change creates or alters a path for auth, sessions, tokens, money, uploads, permissions, crypto, trust-boundary input, or an outside integration, name up to 3 risks in `Security`, each with the task and test covering it. Repo and docs first, then at most one web search round, for facts that move (a CVE, a protocol change); keep project names, internal paths, hosts, and credentials out of queries. Else `Security: none: <reason>`.
- UI work: add a first task that runs `ui-design` build steps 1-3 (find or write DESIGN.md) before any UI task.
- Set edge cases per `code-rules` (read `references/code-rules-edge-cases.md`).
- Read first (MUST): each task gets one line naming the grimoire files to read before its first edit, as paths from the grimoire skill root. Changes code: `references/code-rules.md`, plus `references/self-learn.md` if `.grimoire/learnings.md` exists; tests at a database, client, UI, or budget boundary: `references/test-strategy.md`. Builds UI: also `references/ui-design.md` and `references/ui-design-rules.md` (new screen or style: `references/ui-design-mockup.md`; 2 or more screens or steps: `references/ui-design-flow.md`). Writes DESIGN.md: `references/ui-design-template.md`. Unknown-cause failure: `references/debug.md`. Reviews a diff: `references/code-rules-review-checklist.md` (UI: `references/ui-design-review.md`). Grimoire files only. No code or UI change: `none: <reason>`.

## 5. Self-review before you show it

1. Coverage: every requirement maps to a task. Add a task for each gap.
2. Decisions: each task leaves the implementer one reasonable thing to write.
3. Names: types, signatures, and paths match across tasks.
4. Risks: the failure modes most likely to bite have a test in some task.
5. Proportion: a plan longer than the change it describes is a transcript. Cut it.
6. Dependencies: every `Waits on` ID exists, and no two tasks wait on each other.

Fix issues inline. Do not re-review.

## 6. Save, approve, hand off

- Save first (MUST): write the plan file with `status: draft` and confirm it exists. A plan only in chat or in a tool's own plan mode does not count. Then show its path and a short summary. No code edit before this.
- Read-only mode: show the plan, then save the file as your first write, before any code edit.
- Approval covers only what the user saw. Wait for approval before you implement, then set `status: approved`.
- Large and Split: ask approval and the worktree choice in one question - approve, and work in a separate worktree or on a branch here? Unreachable: use this checkout and say so in `Assumptions`.
- Approving the plan also approves its `Commits` line: one local commit per task on the plan's branch. Do not ask again or leave tasks uncommitted. Push and merge stay forbidden.
- Before the first task (MUST): read `references/plan-execute.md`.
- Start a `task-log` entry with `**Plan:**` and `**Next:**` lines and no Steps: task status lives only in the plan. Do not copy plan text into `.grimoire/progress.md`.

## Plan files

- Path: `.grimoire/plans/YYYYMMDD-NN-<slug>.md`. NN is the count of files with today's prefix + 1 (01, 02, ...); advance past used IDs. Never reuse IDs. Create the folder if missing.
- Keep a plan under about 150 lines. Larger means split into phases.
- A plan file gets committed: no tokens, keys, credentials, or internal hosts.
- Status values: `references/plan-template.md`.
- Keep at most 5 `done` plans. When over, delete the oldest first and log each by name in `.grimoire/progress.md`.

## Clean

Run only when explicitly invoked.

1. Scan `.grimoire/plans/` and list each plan with its path, status, and title.
2. If none exist, report that no plans need cleaning and stop.
3. Ask which files to delete. Never delete without explicit confirmation.
4. Delete only confirmed files and log each deletion in `.grimoire/progress.md`. Only excess `done` plans may be auto-pruned, no other status.
