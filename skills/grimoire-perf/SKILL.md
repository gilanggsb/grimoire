---
name: grimoire-perf
description: Performance checks, investigation, and audits for app code, from backend and data to web front-end and mobile. Prevents memory leaks, unbounded growth, N+1 queries, re-renders, and blocking work while coding; finds why code is slow or memory grows, with before/after numbers; and audits a repo on request. Use when code is slow, laggy, or janky, memory or CPU use grows, the user asks about leaks, re-renders, N+1, bundle size, startup time, a performance budget, or a performance review or audit, when another grimoire skill routes a loop, query, list, listener, timer, cache, or job here, or when the user invokes grimoire-perf. Not for a hang, crash, infinite loop, or failure with an unknown cause (use grimoire-debug), security audits (grimoire-security), or refactoring (grimoire-refactor).
license: MIT
metadata:
  version: "0.1.0"
---

# Grimoire Perf

Project and user instructions override this skill.

- **With grimoire:** if the `grimoire` skill is installed, load it and apply `code-rules` to every code change, and `task-log` for multi-step investigations.
- **Without grimoire:** change only what the task names (no adjacent refactors, cleanups, or unasked dependencies), preserve existing behavior, and back every claim with real command output run after the last edit.
- A hang, crash, or loop that never ends is a bug: use `grimoire-debug` if installed. A slowdown or memory growth with no failure stays here.

## Rules

- Measure before you change code. No number, no claim: every "faster" or "less memory" names the metric, the before and after values, and how you measured.
- Fix the biggest measured cost first. One change at a time; undo a change that did not help.
- Never trade correctness for speed. Existing tests stay green; a cache or batch keeps the same results.
- Never install a profiler, load tool, or dependency without the user's yes. Use what the project or platform already has.
- Never run load tests against a live or shared system. Use local or test environments.
- Budgets, in order: the user's, then the project's (docs, CI, config), then the defaults in `references/general.md`, marked as defaults in every report.
- Framework examples in the area files are stable patterns, not API docs. Check the framework version in the project's manifest or lockfile first. If an example does not fit that version, read the framework's official docs once and say so. Keep project names, internal paths, and hosts out of any web query.
- Keep findings and reports short: one line per item, no pasted profiles or logs.

## Modes

Pick by request. Several can apply.

- **check:** while you plan, write, or review code that touches a loop, recursion, query, list, listener, subscription, timer, cache, queue, file or network I/O, or a background job. Read `references/general.md` and the area file for the code you touch. Apply each item that fits; turn a risky one into an edge case with an expected outcome. No report of its own: findings go into the plan, the code, or the review.
- **investigate:** the user reports slowness, jank, high CPU, or growing memory, or a budget fails. Read `references/investigate.md`.
- **audit:** only when the user asks for a performance audit or review of a repo, path, or diff, or invokes grimoire-perf with no other task. Read `references/audit.md`. Never run an audit unasked.

## Areas

Pick the file for the code, not for the team. A full-stack change can need two.

- Server code, APIs, workers, jobs, queues: `references/backend.md`.
- Browser code, web UI frameworks, bundles, images: `references/frontend.md`.
- Native or cross-platform mobile apps: `references/mobile.md`.
- Queries, schemas, migrations, ORMs, data growth: `references/data.md`.

## Reference files

Load a file only at its step.

- Read `references/general.md` in every mode, before the first area file.
- Read `references/backend.md` when the code runs on a server, worker, or job runner.
- Read `references/frontend.md` when the code runs in a browser.
- Read `references/mobile.md` when the code runs in a mobile app.
- Read `references/data.md` when the code builds queries, changes a schema, or stores data that grows.
- Read `references/investigate.md` when you run investigate.
- Read `references/audit.md` when you run audit.
