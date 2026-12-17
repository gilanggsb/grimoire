# plan

`plan` turns a request into a short list of tasks. Each task has a check you can run. The agent saves the plan as a file, waits for your yes, then does the tasks one by one.

## When to use it

Use it for work that spans several sessions or areas, needs a design choice, or needs your approval first. Use it when you want to think a change through before any code is written, or to run a plan you saved earlier.

Skip it for one obvious change. The agent does that with no plan.

## Try it

- "Plan a CSV export for the orders page. Save the plan before you code."
- "Grill me about my idea for a team calendar."

Call it by name: `/grimoire plan` in Claude Code and OpenCode, `$grimoire plan` in Codex. Antigravity picks it up on its own from your words.

## How it works

```mermaid
flowchart TD
    A[You ask for a change] --> B[Agent sizes the work]
    B --> C[Agent suggests 2 or 3 ways<br/>and recommends one]
    C --> D[Agent saves the plan as a draft file]
    D --> E{You approve?}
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
    A[Request] --> R{Active task in<br/>progress.md?}
    R -- No --> S{Work size?}
    S -- Trivial --> X[Do it, no plan]
    S -- "Small, plan not called" --> Y["Inline list: step -> verify"]
    S -- "Small, plan called" --> W1[Write a short plan]
    S -- Large or Split --> W2[Pick an approach,<br/>write the full plan]
    W1 --> F[Save .grimoire/plans/ID-slug.md<br/>status: draft]
    W2 --> F
    F --> G[Show path and summary]
    G --> H{User approves?}
    H -- Change it --> F
    H -- Yes --> I[status: approved<br/>progress.md: Plan + Next]
    I --> B[Create branch<br/>status: in-progress]

    R -- "Yes, with a Plan line" --> P[List task headings,<br/>read the plan header]
    P --> Q{Plan status?}
    Q -- draft --> G
    Q -- approved --> B
    Q -- in-progress --> L

    B --> L{Runnable open task?}
    L -- Yes --> T[Read that task only]
    T --> U[Test first, implement, verify]
    U --> V{Verify passes?}
    V -- "No, under 3 tries" --> U
    V -- "No, 3 tries" --> Z["Re-plan: edit only affected<br/>tasks, mark (revised)"]
    Z --> Z2[Show you the change]
    Z2 --> Z3{Large change?}
    Z3 -- Yes --> Z4[Wait for your approval]
    Z4 --> L
    Z3 -- No --> L
    V -- Yes --> C["Mark [x] in the plan,<br/>one commit per task"]
    C --> L
    L -- All done --> D[Full checks and review<br/>status: done]
    L -- Tasks wait on each other --> K[status: blocked,<br/>ask the user]
```

Left out of this chart: an active task that does not match your request (the agent asks first).

</details>

## Grill mode

Grill mode is a short interview. The agent offers it once when two or more open decisions could change the plan. Say "grill me" to start it at once.

- The agent checks the repo first and never asks what it can look up.
- It sends up to 3 independent questions at a time, each with a recommended answer.
- It asks about effects in everyday words, not technology.
- "yes" accepts every recommendation. "1c, rest yes" changes one.
- It stops when nothing open can change the plan, or when you say "enough".
- A high-risk decision nobody settled goes on the plan's `Open` line. The task that depends on it does not start.

## What you get

- A plan file in `.grimoire/plans/`, named `YYYYMMDD-NN-<slug>.md`, under about 150 lines. At most 5 finished plans are kept.
- One branch per plan, and one local commit per task, named `T<n>: <summary>`. The agent never pushes or merges.
- Long work is split into phases, one plan file each. By default the planner writes every phase up front and you approve them once, so a cheaper agent can run them all without designing a phase itself. If the planner will run every phase itself, it can mark the plan `Next phase by: self` and plan each phase when the one before it ships.
- Each task names the existing functions it reuses, as `path:function`, and the edge case its test covers.
- The agent that runs the plan checks that every named file and function exists, never invents a missing one, and never weakens a test or check to make it pass without your yes. At the end it reruns every task's check.
- If you can't be reached, the agent approves the plan itself and writes down why. A new dependency, public API change, migration, or deletion waits for you.
- A final report with the commands run and their results, what was not run and why, and decisions the agent made alone.

## Limits

- No plan is saved for trivial work.
- The plan holds decisions, not code.
- Benchmark status: NOT PROVEN. The old tests were retired: one told the agent without the skill to plan anyway, and the other was too easy for any run to fail. On the new `tickets` test, Claude Haiku passed with and without the skill and never loaded `plan`, so the test was made harder; the harder version has not run yet. That means no proven gain, not a proven harm. See [the benchmark results](../../evals/README.md).

## Full rules

- [`plan.md`](../../skills/grimoire/references/plan.md): sizing, questions, tasks, saving.
- [`plan-execute.md`](../../skills/grimoire/references/plan-execute.md): branch, task loop, re-plan, finish.
- [`plan-template.md`](../../skills/grimoire/references/plan-template.md): the plan file format.
- [`grill.md`](../../skills/grimoire/references/grill.md): grill mode.
