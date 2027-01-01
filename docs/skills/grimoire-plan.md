# grimoire-plan

`grimoire-plan` is a separate skill (formerly the `plan` sub-command of `grimoire`). It turns a request into a short list of tasks. Each task has a check you can run. The agent saves the plan as a file, waits for your yes, then does the tasks one by one.

## When to use it

Use it for a new feature, or work that touches 3 or more areas (code, CLI, docs, schema, UI, config), spans more than one session, needs a design choice, or needs your approval first. Use it when you want to think a change through before any code is written, or to run or resume a plan you saved earlier. It also runs inside a tool's own plan mode (Claude Code plan mode, Antigravity Planning mode): the plan you see follows its steps, and after your yes the `.grimoire/plans` file is the first thing written.

Skip it for one obvious change. The agent does that with no plan.

## Try it

- "Plan a CSV export for the orders page. Save the plan before you code."
- "Grill me about my idea for a team calendar."

Call it by name: `/grimoire-plan` in Claude Code, OpenCode, and Antigravity, `$grimoire-plan` in Codex. `/grimoire plan` no longer exists. With the `grimoire` skill installed, it also applies `code-rules` to every code change; without it, a short fallback keeps a check per task and the saved file.

## How it works

```mermaid
flowchart TD
    A[You ask for a change] --> R{Saved plan already<br/>active for this?}
    R -- Yes --> F
    R -- No --> B[Agent sizes the work]
    B --> C[Agent suggests 2 or 3 ways,<br/>recommends one, and stops]
    C --> C2[You pick a way and settle<br/>the open choices]
    C2 --> U[If it touches UI: agent writes the flow<br/>and offers a mockup]
    U --> D[Agent saves the plan as a draft file]
    D --> E{You approve the plan,<br/>and pick worktree or branch?}
    E -- Change it --> D
    E -- Yes --> F[Agent makes a branch]
    F --> G[Agent does one task,<br/>test first, then checks it]
    G --> H{More tasks?}
    H -- Yes --> G
    H -- No --> I[Final checks and report]
```

Left out of this chart: a small change shown inline with no file, and a task that fails 3 times (the agent then re-plans). See the detailed flow.

<details>
<summary>Detailed flow</summary>

```mermaid
flowchart TD
    A[Request] --> R{Approved, in-progress, or blocked<br/>plan in .grimoire/plans?}
    R -- No --> S{Work size?}
    S -- Trivial --> X[Do it, no plan]
    S -- "Small, plan not called" --> Y["Inline list: step -> verify"]
    S -- "Small, plan called" --> W1[Write a short plan]
    S -- "Large (3+ areas, 2+ sessions,<br/>design choice, approval) or Split" --> W0[List 2 or 3 approaches,<br/>ask only the open choices, stop]
    W0 --> UR{User reachable?}
    UR -- Yes --> W3[User picks and settles<br/>the open choices]
    UR -- No --> W4[Agent decides, records<br/>the reason in Assumptions]
    W3 --> U1{Touches UI?}
    W4 --> U1
    U1 -- Yes --> U2[Write the flow, make a mockup if offered<br/>and accepted, saved with the plan]
    U1 -- No --> W2[Write the full plan]
    U2 --> W2
    W1 --> F[Save .grimoire/plans/ID-slug.md<br/>status: draft]
    W2 --> F
    F --> G[Show path and summary]
    G --> UR2{User reachable?}
    UR2 -- Yes --> H{"Approve the plan, and work in<br/>a worktree or a branch here?"}
    UR2 -- No --> CR{Critical, hard to reverse,<br/>or dirty tree?}
    CR -- Yes --> K2[status: blocked,<br/>implement nothing, report]
    CR -- No --> I
    H -- Change it --> F
    H -- Yes --> I[status: approved<br/>progress.md: Plan + Next]
    I --> B[Create branch<br/>status: in-progress]

    R -- "Yes, it fits the request" --> P[List task headings,<br/>read the plan header]
    P --> Q{Plan status?}
    Q -- draft --> G
    Q -- approved --> B
    Q -- in-progress --> L
    Q -- blocked --> L

    B --> L{Runnable open task?}
    L -- Yes --> T[Read that task only]
    T --> T2[Read its Read first files<br/>not read this session]
    T2 --> U[Test first, implement, verify]
    U --> V{Verify passes?}
    V -- "No, under 3 tries" --> U
    V -- "No, 3 tries" --> Z["Re-plan: edit only affected<br/>tasks, mark (revised)"]
    Z --> Z2[Show you the change]
    Z2 --> Z3{Large change?}
    Z3 -- Yes --> Z4[Wait for your approval]
    Z4 --> L
    Z3 -- No --> L
    V -- Yes --> C["Mark [x], write Loaded,<br/>one commit per task"]
    C --> L
    L -- All done --> D[Full checks and review<br/>status: done]
    L -- Tasks wait on each other --> K[status: blocked,<br/>ask the user]
```

Left out of this chart: an active task that does not match your request (the agent asks first).

</details>

## When it asks for your approval

The agent asks two different things, in two messages. First it asks only the open choices, such as which way to build it. Once you answer, it saves or updates the plan file, shows it, and asks you to approve that plan. The first message never asks for approval or offers a default such as "if you don't answer, I'll use this checkout"; the worktree question comes with the approval question (0.1.3). Silence, a pick, an answer to another question, or "your defaults are fine" does not count as approval, so no code is written until you approve the saved plan itself.

## UI work

When the work adds or changes a screen, page, component, route, or user flow, the agent does the UI design before it writes the tasks, right after you pick the way to build it (0.2.0). With `grimoire-ui` installed:

- It writes the user flow into the plan under `## Flow` without asking, when 2 or more screens, steps, or routes change.
- It offers an HTML mockup once for a new screen or style whose look is still open, and allows up to 2 revisions. Ask for one and it starts at once.
- Each mockup is saved at `.grimoire/plans/<plan-id>/<screen>.html`, committed with the plan, and deleted with it.
- The plan's `UI` line lists the flow, the mockups, and the look decisions they settled. Each UI task has a `Mockup` line, and the agent opens that file before the task's first edit.
- One approval covers the plan, the flow, and the mockups.

Without `grimoire-ui`, the plan gets a one-line flow and a screen list, no mockup, and a note suggesting you install it.

## Grill mode

Grill mode is a short interview. Its rules stay in the `grimoire` skill (`grill.md`); `grimoire-plan` offers it once when two or more open decisions could change the plan. Say "grill me" to start it at once.

- The agent checks the repo first and never asks what it can look up.
- It sends up to 3 independent questions at a time. Choice questions come with a recommended answer.
- It asks about effects in everyday words, not technology.
- "yes" accepts every recommendation. "1c, rest yes" changes one.
- It stops when nothing open can change the plan, or when you say "enough".
- A high-risk decision nobody settled goes on the plan's `Open` line. The task that depends on it does not start.

## Skills each task reads

Each task in the plan has a `Read first` line. It names the skill files that the agent reads before the task's first edit, such as `grimoire/references/code-rules.md` for a code change. The paths start at the skills folder, so they work the same in every tool, and in a new session or another tool than the one that wrote the plan. Older plans name bare `references/...` paths; those are `grimoire` files. A task that touches a network or file call, query, loop over data, list, listener, timer, cache, queue, or job also names the [grimoire-perf](grimoire-perf.md) general and area files, if that skill is installed.

When a task ends, the agent writes a `Loaded` line under it: the grimoire files it really opened, and any other skill it used. The final report names each task whose `Loaded` line misses a file from `Read first`. So if an agent skipped `code-rules`, you can see it in the plan.

## What you get

- A plan file in `.grimoire/plans/`, named `YYYYMMDD-NN-<slug>.md`, under about 150 lines. At most 5 finished plans are kept.
- One branch per plan, and one local commit per task, named `T<n>: <summary>`. The agent never pushes or merges.
- A final report with the commands run and their results, what was not run and why, and decisions the agent made alone.

## Limits

- No plan is saved for trivial work.
- The plan holds decisions, not code.
- A task that adds a dependency records the package check and the pinned version. No step pipes a download into a shell.
- Benchmark status: proven on Claude Haiku when you call it by name, not when it must start on its own. In `make bench` (2026-12-31, 3 runs each), `plan-gate-explicit` scored 10, 10, 10 against a `plan-gate` baseline of 2, 1, 0 (+9.0, every run passed). With a neutral prompt, Haiku loaded the skill on its own in 4 of 6 runs with the 0.1.2 and 0.1.3 description (0 of 3 with 0.1.1), so starting on its own is not proven; every 0.1.3 run that loaded it waited for approval. On Antigravity Hydrogen it started on its own in 3 of 3 runs (+7.3), with a global rule active that asks for a plan before code. So on Claude, say "plan" or call `/grimoire-plan`. See [the benchmark results](../../evals/README.md).

## Full rules

- [`SKILL.md`](../../skills/grimoire-plan/SKILL.md): resume check, sizing, questions, Read first, saving.
- [`plan-tasks.md`](../../skills/grimoire-plan/references/plan-tasks.md): writing tasks and the self-review.
- [`plan-execute.md`](../../skills/grimoire-plan/references/plan-execute.md): branch, task loop, re-plan, finish.
- [`plan-ui.md`](../../skills/grimoire-plan/references/plan-ui.md): flow and mockups for UI work.
- [`plan-template.md`](../../skills/grimoire-plan/references/plan-template.md): the plan file format.
- [`grill.md`](../../skills/grimoire/references/grill.md): grill mode.
