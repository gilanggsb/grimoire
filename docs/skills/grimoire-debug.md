# grimoire-debug

`grimoire-debug` makes the agent find the real cause of a failure before it changes code. It then writes a failing regression test, makes one fix, checks for the same pattern across the repo, and proves it works.

## When to use it

Use it for a failing test, a CI error, a flaky or order-dependent bug, a crash, or a production incident when you do not yet know the cause. If reading the error immediately shows a trivial, obvious typo, it takes a fast-exit: failing test, fix, verify, report (no hypothesis loop or case file).

Skip it for a small fix whose cause and change are already stated. That stays in `grimoire` (`code-rules`). A hang or a loop that never ends stays here, but slow code or growing memory with no failure goes to [grimoire-perf](grimoire-perf.md).

## Try it

- "The checkout test fails on CI but passes on my machine. Find the root cause."
- "Users get a 500 error on login since yesterday. Debug it."

Call it by name: `/grimoire-debug` in Claude Code, OpenCode, and Antigravity, or `$grimoire-debug` in Codex (or describe the failure in plain words).

## How it works

```mermaid
flowchart TD
    A[You report a failure] --> B[Agent reads the error,<br/>logs, and recent changes]
    B --> C[Agent writes the smallest<br/>failing test]
    C --> D[Agent tests one guess<br/>at a time]
    D --> E[Agent makes one fix<br/>for the root cause]
    E --> F{Test and full suite pass?}
    F -- Yes --> G[Agent writes the report<br/>and a case file when needed]
    F -- No, under 3 fixes --> D
    F -- No, 3 fixes --> H[Agent stops and reports<br/>what it ruled out]
```

Left out of this chart: production incidents (the agent proposes a rollback first and asks you) and bugs it cannot reproduce. See the detailed flow.

<details>
<summary>Detailed flow</summary>

```mermaid
flowchart TD
    A[Failure with unknown cause] --> K{Slow or memory grows,<br/>with no failure or hang?}
    K -- Yes --> KP[Hand off to grimoire-perf]
    K -- No --> M{Production and users<br/>harmed now?}
    M -- Yes --> N[Propose a rollback or flag,<br/>ask first, call it a mitigation]
    M -- No --> B
    N --> B[Gather evidence:<br/>grep past cases by Signature,<br/>read error, trace, logs, changes]
    B --> C[Reproduce: smallest failing<br/>test, see it fail]
    C --> D{Reproduced?}
    D -- No --> S[Stop: report evidence,<br/>propose logging or checks]
    D -- Yes --> H[Write one hypothesis:<br/>X causes it because Y]
    H --> T[Test it, most likely first,<br/>one change at a time]
    T --> U{Hypothesis holds?}
    U -- No --> H
    U -- Yes --> F[One fix for the root cause,<br/>no unrelated changes]
    F --> V{Reproduce test and<br/>full suite pass?}
    V -- "No, under 3 failed fixes" --> H
    V -- "No, 3 failed fixes" --> Z[Stop: report what was tried,<br/>ruled out, and suspected]
    V -- Yes --> W{Case file needed?}
    W -- "Flaky, order-dependent,<br/>cross-module, production" --> Y[Write case file<br/>in .grimoire/debug/]
    W -- "Cause obvious from the error" --> R
    Y --> R[Report: Symptom, Reproduce,<br/>Cause, Fix, Evidence]
```

</details>

## What you get

- A report with these labels: Symptom, Reproduce, Cause, Fix, Same pattern, Evidence. Production bugs also get Impact. A case file also lists Files.
- Reproduce steps you can run without the agent, with real commands. For a UI bug it gives the click path too.
- A case file in `.grimoire/debug/YYYY-MM-DD-<slug>.md`, at most 15 lines, for flaky, order-dependent, cross-module, and production bugs. At most 20 are kept. A trivial bug needs only its regression test.
- A fix for the root cause. If only a symptom fix is possible, it is labeled a workaround and the real cause is named.

## Limits

- The agent never weakens, skips, or deletes a test to make it pass.
- After 3 failed fixes it stops and asks you.
- In code from outside your project, such as an issue's sample repo, it reads install scripts and files that run on open before it installs or runs tests.
- It searches the code for the same pattern and lists every match, but fixes them only if you ask.
- Benchmark status: PROVEN when you call it by name. On the `rates-explicit` test (a bug that shows only in one test order), Claude Sonnet passed 3 of 3 runs, +8.0 points over runs without the skill, and Claude Haiku passed 3 of 3, +6.2. The gain came from the regression test and the reproduce command. When the prompt did not name the skill, it loaded in 0 of 6 runs, so starting on its own is not proven. OpenCode was tested only on an older version (+4.7, 2 of 3 runs passed). See [the benchmark results](../../evals/README.md).

## Full rules

- [`SKILL.md`](../../skills/grimoire-debug/SKILL.md): scope, fast-exit, standalone guardrails, steps, report labels, and case files.
- [`code-rules.md`](../../skills/grimoire/references/code-rules.md): also applied when `grimoire` is installed.
