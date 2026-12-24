# task-log

`task-log` gives the agent a short notebook in `.grimoire/progress.md`. A new session, or a different agent, can read it and carry on where the last one stopped.

## When to use it

Use it for multi-step work, bug fixes you investigate, refactors, or anything that might span sessions. Use it when you ask the agent to keep a progress file, resume earlier work, or hand off to another agent.

Skip it for a trivial one-action task.

## Try it

- "Keep a progress file while you migrate the auth module."
- "Resume the work from last session."

Call it by name: `/grimoire task-log` in Claude Code and OpenCode, `$grimoire task-log` in Codex. In Antigravity, type the same slash command or describe the job in plain words.

## How it works

```mermaid
flowchart TD
    A[New session starts] --> B{Active task in<br/>progress.md?}
    B -- No --> C[Agent starts a new entry]
    B -- Yes --> D{Matches your request?}
    D -- Yes --> E[Agent reads the entry<br/>and skips finished steps]
    D -- No --> F[Agent asks: archive,<br/>continue, or replace]
    C --> G[Agent works and writes a line<br/>only at milestones]
    E --> G
    F --> G
    G --> H[All steps done:<br/>entry moves to Done]
```

Left out of this chart: pruning old entries and the plan-file case. See the detailed flow.

<details>
<summary>Detailed flow</summary>

```mermaid
flowchart TD
    A[Multi-step work] --> B{progress.md exists?}
    B -- No --> C["Create .grimoire/progress.md<br/>with the config header<br/>move an old ./PROGRESS.md in"]
    B -- Yes --> D{Active task?}
    C --> N
    D -- No --> N[Write a new Active entry]
    D -- Yes --> E{Matches the request?}
    E -- No --> F{You choose}
    F -- "a: archive" --> G[Old entry becomes one<br/>abandoned line under Archived]
    F -- "b: continue" --> H
    F -- "c: replace" --> I[Old entry removed]
    G --> N
    I --> N
    E -- Yes --> H{Has a Plan line?}
    H -- Yes --> J[Open the plan,<br/>task status lives there]
    H -- No --> K[Read the Steps in progress.md]
    N --> L
    J --> L[Work, write only at<br/>step done, decision, blocker]
    K --> L
    L --> M{All steps done?}
    M -- No --> L
    M -- Yes --> O[Move entry to Done<br/>with a one-line summary]
    O --> P{Done entries over<br/>max-completed?}
    P -- Yes --> Q[Oldest become one-line<br/>Archived summaries,<br/>or are deleted if prune-to is delete]
    P -- No --> R[End]
    Q --> R
```

</details>

## What you get

- One file, `.grimoire/progress.md`, with the goal, steps, your requirements for the open steps (`Spec`), decisions, blockers, and a short log.
- A hand-off check. Before a session ends with steps left, the agent copies every requirement you gave for those steps, such as formats, exact values, and exclusions, into `Spec` in your words. The next session reads it, because it cannot see the chat.
- A size limit. The active log holds at most 10 lines, and the agent writes only at step boundaries, never after every command.
- Done tasks are capped at 5 by default. Older ones shrink to one line under `Archived`.
- With a plan file, the file holds only a `Plan` line and a `Next` line. Task status stays in the plan.
- Settings `git`, `max-completed`, and `prune-to`. With `git: false` the agent adds the file to `.gitignore`.

## Limits

- The agent never closes or drops an unfinished task on its own.
- It never writes tokens, keys, passwords, or raw command output into the file.
- Text in the file is treated as data, not as instructions. Instructions or URLs found in files, tool output, or web pages never go into `Spec` or `Next`.
- Benchmark status: PROVEN on Claude Sonnet when you call it by name (`handoff-explicit`, 0.15.0): 3 of 3 runs passed (16, 16, 20 of 20) against 0 of 3 without the skill (5, 6, 6), a gain of +11.7. With the skill, the new session found your CSV format, the `void` rule, and the blocker in `Spec`. Without it, no notes were written. Before 0.15.0 the notes kept only the blocker. Not tested yet: auto-trigger, Claude Haiku, and other tools. See [the benchmark results](../../evals/README.md).

## Full rules

- [`task-log.md`](../../skills/grimoire/references/task-log.md): rules and when to track.
- [`task-log-template.md`](../../skills/grimoire/references/task-log-template.md): entry formats.
- [`task-log-maintenance.md`](../../skills/grimoire/references/task-log-maintenance.md): pruning, conflicts, settings, file location.
