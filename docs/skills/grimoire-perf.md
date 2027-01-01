# grimoire-perf

`grimoire-perf` keeps your app fast and its memory flat. While the agent codes, it checks loops, queries, lists, listeners, timers, caches, and jobs for leaks, unbounded growth, N+1 queries, re-renders, and blocking work. When something is slow or memory grows, it measures first and fixes one cause at a time, with before and after numbers. On request, it audits a repo and lists what can grow out of control.

## When to use it

Use it when a screen or endpoint is slow or janky, memory or CPU keeps climbing, you want a performance review before a release, or you have a budget to meet (page load, frame time, API latency, bundle or app size).

Skip it for a hang, a crash, or a loop that never ends: that is a bug for [grimoire-debug](grimoire-debug.md). Skip it too for a security audit ([grimoire-security](grimoire-security.md)) or a refactor ([grimoire-refactor](grimoire-refactor.md)).

## Try it

- "Use grimoire-perf: the orders page takes 4 seconds with 10k rows."
- "Memory grows every time I open the chat screen. Use grimoire-perf."
- "Run a grimoire-perf audit on this repo."

Call it by name: `/grimoire-perf` in Claude Code, OpenCode, and Antigravity, or `$grimoire-perf` in Codex. You rarely need to call check mode yourself: when `grimoire` is installed, `code-rules` MUST 14 has the agent read the matching checklist before the first edit when a change adds or touches a network or file call, query, loop over data, list, listener, timer, cache, queue, or job, and list it under Evidence. `grimoire-plan` lists it under a task's `Read first`, and the `grimoire-ui` review uses it for long lists, images, and re-renders.

## How it works

```mermaid
flowchart TD
    A[Request or routed change] --> B{Which mode?}
    B -- Code touches a loop, query,<br/>list, listener, timer, cache, or job --> C[Check: read general.md<br/>and one area file]
    C --> D[Risky items become edge cases,<br/>code, or review findings]
    B -- Slow, janky, or memory grows --> E[Investigate: state the symptom<br/>as a number and set the budget]
    E --> F[Reproduce and measure a baseline]
    F --> G[Profile, then one hypothesis]
    G --> H[Fix one cause, measure again]
    H -- No better --> G
    H -- Better --> I[Add a guard and search<br/>for the same pattern]
    B -- You ask for an audit --> J[Audit: map where cost can grow]
    J --> K[Run each area checklist,<br/>try to disprove each finding]
    K --> L[Report to .grimoire/perf/audit.md]
    B -- Hang, crash, or endless loop --> M[Hand off to grimoire-debug]
```

## What you get

- Check mode: no report of its own. Risks show up as edge cases in the plan, as code that releases what it acquires and has limits, or as review findings.
- Investigate: a short report with symptom, baseline (value, tool, input size, run count), cause with file and line, fix, result against the budget, the regression guard added, the same pattern elsewhere, and what was not measured.
- Audit: one line per finding, `path:line | severity | area | problem and how it grows | fix`, High first, a `Not confirmed` list, and an end line that names the budgets used and every check not run. The report goes to `.grimoire/perf/audit.md` and is overwritten each time. When there are High findings, the reply offers to fix them.
- Budgets come from you first, then from your project. With neither, the agent uses public defaults and labels them `default`: Core Web Vitals for the web (LCP 2.5 s, INP 200 ms, CLS 0.1), 16 ms per frame at 60 Hz for mobile, and no input left waiting 5 s. The backend has no public default, so it compares before and after.

## Checklist

- General: loops and recursion that always stop, bounded retries with backoff, caches and queues with a limit, timeouts on every call, no repeated work in hot paths, everything acquired released on every path, bounded concurrency.
- Backend: pagination, N+1, payload size, blocking calls on an event loop, shared connection pools, background jobs that retry with a limit, short transactions.
- Front-end: re-renders, effects and watchers that loop, cleanup of listeners and timers on unmount, virtualized long lists, debounced input, lazy-loaded routes, images and bundle size, long tasks on the main thread.
- Mobile: disposing controllers and subscriptions, no screen held by a long-lived object, work off the UI thread, lazy lists, images decoded at display size, no tight polling, startup and app size.
- Data: indexes and query plans, batched writes, migrations that do not lock large tables, retention for data that grows, cache stampedes, pool size across instances.

Each area file gives one-line examples for common frameworks (React, Vue, Angular, Flutter, React Native, Android, iOS, popular ORMs). They name stable patterns, not API details. The agent checks your framework version first and reads the official docs once when an example does not fit.

## Limits

- It never installs a profiler or load tool without your yes, and never load-tests a live or shared system.
- Audit and investigate read code and run local measurements. Production traces and real-device runs are listed under `Not run` when the agent cannot get them.
- To fix audit findings, ask for it. Each fix goes through investigate, one finding per change, with numbers.
- Benchmark status: NOT PROVEN. On `perf-explicit` (a slow orders page and a growing worker, both named in the prompt) Claude Haiku passed 3 of 3 runs with 20 each, but runs without the skill also passed (17, 20, 20), a gain of +1.0. The fixture was too easy. `perf-feature`, a normal feature task that never mentions performance, was saturated too while its code hinted the fixes (Claude Haiku +1.0, OpenCode +0.0); its version 2 without hints has no run yet. See [the benchmark results](../../evals/README.md).

## Full rules

- [`SKILL.md`](../../skills/grimoire-perf/SKILL.md): scope, rules, modes, and routing.
- [`general.md`](../../skills/grimoire-perf/references/general.md): checks for every area and the default budgets.
- [`backend.md`](../../skills/grimoire-perf/references/backend.md), [`frontend.md`](../../skills/grimoire-perf/references/frontend.md), [`mobile.md`](../../skills/grimoire-perf/references/mobile.md), [`data.md`](../../skills/grimoire-perf/references/data.md): area checklists.
- [`investigate.md`](../../skills/grimoire-perf/references/investigate.md) and [`audit.md`](../../skills/grimoire-perf/references/audit.md): the two modes you call by name.
