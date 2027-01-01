# code-rules

`code-rules` keeps the agent's code changes small, tested, and honest. It changes only what you asked for, and it shows proof that the checks passed.

## When to use it

Use it whenever the agent writes, changes, or reviews code, fixes a bug with a known cause, reviews a diff, or writes acceptance criteria. It also runs next to other sub-commands whenever code changes.

Skip it for explaining code or non-code writing.

## Try it

- "Add a discount field to the order total. Follow code-rules."
- "Review this diff against code-rules."

Call it by name: `/grimoire code-rules` in Claude Code and OpenCode, `$grimoire code-rules` in Codex. In Antigravity, type the same slash command or describe the job in plain words.

## How it works

```mermaid
flowchart TD
    A[You ask for a code change] --> B[Agent lists assumptions<br/>and edge cases]
    B --> C[Agent writes a test first]
    C --> D[Agent changes only<br/>what you asked for]
    D --> E[Agent runs format, lint, type check]
    E --> F{Checks pass?}
    F -- No, under 3 tries --> D
    F -- No, 3 tries --> G[Agent stops and asks you]
    F -- Yes --> H[Agent reports commands<br/>and results]
```

Left out of this chart: the review path (see the detailed flow) and small multi-step work, where the agent writes a short "step -> verify" list first with no approval wait.

<details>
<summary>Detailed flow</summary>

```mermaid
flowchart TD
    A[Code task] --> B{Several steps?}
    B -- "Large or needs approval" --> P[Use grimoire-plan]
    B -- "Small, several steps" --> L["Inline list:<br/>step -> verify"]
    B -- One step --> E
    L --> E[Planner: assumptions,<br/>readings, edge cases]
    P --> E
    E --> PF{MUST 14: network or file call, query,<br/>loop, listener, timer, cache, or job?}
    PF -- "Yes, grimoire-perf installed" --> PR[Read grimoire-perf<br/>general and area file]
    PF -- No --> I
    PR --> I[Implementer: change only<br/>what the criteria name]
    I --> T[Test for changed behavior<br/>bug fix: test fails first]
    T --> C[Coordinator: formatter,<br/>linter, type check]
    C --> D{Pass?}
    D -- No --> I
    D -- Yes --> R{Diff changes UI files?}
    R -- Yes --> U[Also run the<br/>grimoire-ui review]
    R -- No --> V[Reviewer: MUST rules, review<br/>checklist, grimoire-perf check<br/>if the diff touches those parts]
    U --> V
    V --> W{A MUST rule fails?}
    W -- Yes --> I
    W -- "No, SHOULD notes only" --> X[Approved with notes]
    X --> Z["Report: commands run,<br/>results, not run"]
```

Also left out: after 3 failed attempts at one goal, the agent stops, shows the output, and asks you.

</details>

## What you get

- Small diffs: every changed line traces to your request. No side refactors, no reformatting.
- A test for changed behavior. A bug fix has a test that fails before the fix.
- No new dependency, public API change, or migration without your approval.
- Before it adds a package, the agent checks the registry (real name, not a look-alike, fitting owner) and tells you if the package is new or little used. It pins versions in the lockfile, installs with install scripts off when it can, never pipes a download into a shell, and leaves its own permission and hook config alone unless you ask.
- No check made to pass by weakening it: no skipped tests, lowered thresholds, new suppressions, or `--no-verify` without your approval.
- The agent stays out of `.env` and credential files unless the task needs them, and never shows a secret value.
- UI components only render and handle events; data fetching and business rules stay in your service, hook, or store layer.
- No obvious waste: no N+1 queries, no nested loops over large data, no repeated I/O in hot paths. When [grimoire-perf](grimoire-perf.md) is installed and a change adds or touches a network or file call, query, loop over data, list, listener, timer, cache, queue, or job, the agent must read its matching checklist before the first edit and list it under Evidence (MUST 14), and a review applies the same checklist.
- No added debug code, dead code, or commented-out code. Unused names the agent finds in touched files stay in place and are listed.
- A closing report with `Commands run`, `Results`, `Not run` with a reason, and `Dead code`. The agent never claims a check passed without its output.
- In a review: changes requested for any broken MUST rule, and notes only for SHOULD issues.

## Limits

- The rules lean toward caution over speed. For a trivial task the agent uses judgment.
- Benchmark status: PROVEN on Claude Haiku when you call it by name. On `pricing2-explicit` (two seeded bugs, two unused functions, scored out of 18), every run with the skill passed: 17.7 against 11.0 without it, a gain of +6.7 over 3 runs each. With the skill the agent wrote a failing test before each fix and named the unused functions without deleting them. Without naming the skill, the `pricing` test showed a small gain on Claude Haiku, not proven. Most of it came from Grimoire's own plan and progress formats, not from better code. The review tests showed no proven gain. That means no proven gain, not a proven harm. See [the benchmark results](../../evals/README.md).

## Full rules

- [`code-rules.md`](../../skills/grimoire/references/code-rules.md): roles, MUST and SHOULD rules.
- [`code-rules-edge-cases.md`](../../skills/grimoire/references/code-rules-edge-cases.md): the edge-case list used when planning.
- [`code-rules-review-checklist.md`](../../skills/grimoire/references/code-rules-review-checklist.md): the diff review checklist.
