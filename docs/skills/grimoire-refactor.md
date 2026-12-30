# grimoire-refactor

`grimoire-refactor` is a separate skill, next to `grimoire`. It makes the agent refactor or simplify working code without changing what the code does, and prove that nothing changed.

## When to use it

Use it to clean up, simplify, untangle, or reduce nesting in code that works: remove duplication or dead code, extract or rename functions, make it easier to read.

Skip it for new features, bug fixes, or speed work. Those go to `grimoire` (`code-rules`), `grimoire-debug`, or `grimoire-plan`.

## Try it

- "`build_invoice` is hard to read. Refactor it without changing what it returns."
- "Simplify the code I changed on this branch."

Call it by name: `/grimoire-refactor` in Claude Code and OpenCode, `$grimoire-refactor` in Codex. In Antigravity, type `/grimoire-refactor` or describe the job in plain words.

## How it works

```mermaid
flowchart TD
    A[You ask for a refactor] --> B[Agent reads the code,<br/>its tests, and every caller]
    B --> C{More than 3 files or<br/>a public API change?}
    C -- Yes --> P[Agent writes a plan<br/>and waits for you]
    C -- No --> D[Agent writes a behavior map<br/>and adds tests that lock it]
    P --> D
    D --> E[Agent makes one small change]
    E --> F{All tests pass?}
    F -- Yes, more to do --> E
    F -- No --> G[Agent reverts that change,<br/>never the test]
    G --> E
    F -- Yes, done --> H[Agent checks edge values<br/>and writes the report]
```

The report lists the behavior map, the tests added, what was removed and why it was safe, what was considered and not built, code that was left alone, and the commands run.

## Rules that matter most

- Existing tests stay as they are. A test that needs a change means behavior changed.
- Names, signatures, error messages, and the order of side effects stay the same unless you ask.
- No new class, layer, or dependency unless it removes duplication that exists now.
- Dead code is deleted only after a search finds no caller, string lookups included.
- Code outside the target is not touched, even when it is messy.

## Does it work?

Proven on Claude Haiku in one batch. On `tidy`, whose prompt does not name the skill, every run with the skill passed and the skill loaded on its own: 19.0 against 14.3 without it, a gain of +4.7 over 3 runs each. With the skill the agent added tests that caught 5 or 6 of 6 mutants; without it, the agent added no tests. The runs used version 0.1.0 and were not reviewed. Claude Sonnet and OpenCode are not tested. See [the benchmark results](../../evals/README.md#current-status).
