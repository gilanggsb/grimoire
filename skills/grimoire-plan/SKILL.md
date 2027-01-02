---
name: grimoire-plan
description: "Plan before you code: sizes the work, compares approaches, saves verifiable tasks to a plan file in .grimoire/plans, asks the open choices, and waits for approval before any edit, then runs one task per commit. Use when, before writing code, a request adds features or operations, spans several files, layers, or docs, or leaves a design choice undecided, even if the user never says plan; when the user says plan, rencana, or plan mode, or wants to think a change through; when they ask to execute, resume, or continue a saved plan, or a session finds an approved or in-progress plan in .grimoire/plans; and inside a tool's built-in plan mode. Not for a small fix whose cause is known (use grimoire code-rules), unknown-cause debugging (grimoire-debug), refactoring (grimoire-refactor), UI design (grimoire-ui), or security audits (grimoire-security)."
license: MIT
metadata:
  version: "0.2.3"
---

# Grimoire Plan

Project and user instructions override this skill.

- **With grimoire:** if the `grimoire` skill is installed, load it. Apply its `code-rules` to every code change (this skill extends its Planner role: assumptions, readings, push back, verify checks), its `grill` mode for interviews, and its `task-log` for progress.
- **Without grimoire:** each task still has a verify check, changes only what it names, adds no dependency, public API, or migration without approval in the task, and reports real command output run after the last edit.
- `grimoire-plan clean` runs only when the user invokes it: read `references/plan-clean.md`.

## 0. Resume first

If `.grimoire/plans/` exists, run `grep -lE '^status: (approved|in-progress|blocked)' .grimoire/plans/*.md`. A match that fits the request, or a request to continue: read `references/plan-execute.md` and resume it; start no new plan. Several fit: ask which.

## 1. Size the work

Pick the smallest size that fits and say it; the user can override.

| Size | When | Output |
|---|---|---|
| Trivial | One obvious change; the request holds everything. | No plan unless asked. Stop using this skill. |
| Small | One session, 1-2 areas, about 5 steps or fewer, no design choice. | Called explicitly: short plan file, skip step 3. Else: inline "step -> verify" list per `code-rules`; stop using this skill. |
| Large | 3 or more areas (module, CLI, docs, schema, UI, config), more than one session, a design choice, or approval-gated work. | Plan file from `references/plan-template.md`, asked for or not. |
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

List 2 or 3 ways to build it, one line of trade-off each, and recommend one with the reason. The user picks before you write or save the plan (unreachable: the rule above). End that message with the open choices and stop: no plan approval, no worktree question, and no "if you don't answer, I'll ..." default. If only one reasonable way exists, say so and skip this step.

If 2 or more open decisions could still change the plan, add one line to that message, or send it alone if you skipped this step: "Want me to grill you deeper on this?" On yes, or when the user asks to be grilled, read `grimoire/references/grill.md` (without `grimoire`: up to 3 numbered questions, each with `Recommended:` and its downside, then play back the decisions). No offer when the user is unreachable or told you to decide alone.

UI: when the work adds or changes a screen, page, component, route, or user flow, read `references/plan-ui.md` after the approach pick and before step 4.

## 4. Write tasks

Read `references/plan-tasks.md` before you write the first task, and run its self-review before you show the plan.

Read first (MUST): each task gets one line naming the skill files to read before its first edit, as paths from the skills folder. Changes code: `grimoire/references/code-rules.md`, plus `grimoire/references/self-learn.md` if `.grimoire/learnings.md` exists. Builds UI or user flows: also `grimoire-ui` if installed. Unknown-cause failure: `grimoire-debug` if installed. Touches a network or file call, query, loop over data, list, listener, timer, cache, queue, or job: also `grimoire-perf/references/general.md` and its area file if installed. Reviews a diff: `grimoire/references/code-rules-review-checklist.md` (UI: `grimoire-ui` review). No code or UI change: `none: <reason>`.

## 5. Save, approve, hand off

- Save first (MUST): write the plan file with `status: draft` and confirm it exists. A plan only in chat or in a tool's own plan file does not count. Then show its path and a short summary. No code edit before this.
- Built-in plan mode or any read-only mode: follow these steps for the plan you show. After approval, your first write is the `.grimoire/plans` file, before any code edit.
- Approval covers only what the user saw. Ask for it in its own message, only after every open choice is settled and the file is saved. Approval is a reply that approves this plan; silence, a pick, an answer to another question, or "your defaults are fine" is not: save or update the plan, show it, and ask. Wait for approval before you implement, then set `status: approved`.
- Large and Split: put the worktree choice in that approval message - approve, and work in a separate worktree or on a branch here? Never assume an answer to it. Unreachable user only: use this checkout and say so in `Assumptions`.
- Approving the plan also approves its `Commits` line: one local commit per task on the plan's branch. Do not ask again or leave tasks uncommitted. Push and merge stay forbidden.
- Before the first task (MUST): read `references/plan-execute.md`.
- Start a `task-log` entry with `**Plan:**` and `**Next:**` lines and no Steps: task status lives only in the plan. Do not copy plan text into `.grimoire/progress.md`.

## Plan files

- Path: `.grimoire/plans/YYYYMMDD-NN-<slug>.md`. NN is the count of files with today's prefix + 1 (01, 02, ...); advance past used IDs. Never reuse IDs. Create the folder if missing.
- Keep a plan under about 150 lines. Larger means split into phases.
- A plan file gets committed: no tokens, keys, credentials, or internal hosts.
- Status values: `references/plan-template.md`.
- Keep at most 5 `done` plans. When over, delete the oldest first, with its `.grimoire/plans/<plan-id>/` folder, and log each by name in `.grimoire/progress.md`.

## Reference files

Load a file only at its step.

- Read `references/plan-ui.md` at step 3 when the work touches UI or a user flow.
- Read `references/plan-tasks.md` when you write tasks (step 4).
- Read `references/plan-template.md` when you write a plan file.
- Read `references/plan-execute.md` when you implement or resume a plan file.
- Read `references/plan-clean.md` when the user invokes `grimoire-plan clean`.
