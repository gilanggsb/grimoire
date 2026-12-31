# clean

`clean` is a command of the separate `grimoire-plan` skill. It lists your saved plans and deletes the ones you pick. It runs only when you call it by name, and it deletes only after you confirm.

## When to use it

Use it when old plan files in `.grimoire/plans/` pile up and you want to clear some.

Skip it if you want the agent to decide what to delete. It never does that.

## Try it

- "Run grimoire-plan clean."
- "Use grimoire-plan clean to show my saved plans. I want to delete the old ones."

Call it by name: `/grimoire-plan clean` in Claude Code, OpenCode, and Antigravity, `$grimoire-plan clean` in Codex. `/grimoire clean` no longer exists. `clean` never auto-triggers.

## How it works

```mermaid
flowchart TD
    A[You call clean] --> B[Agent lists each plan<br/>with path, status, and title]
    B --> C{Any plans?}
    C -- No --> D[Agent says nothing to clean<br/>and stops]
    C -- Yes --> E[Agent asks which files<br/>to delete]
    E --> F{You confirm?}
    F -- No --> G[Nothing is deleted]
    F -- Yes --> H[Agent deletes only<br/>the files you named]
    H --> I[Agent logs each deletion<br/>in .grimoire/progress.md]
```

## What you get

- A list of plans in `.grimoire/plans/`, each with path, status, and title.
- Only the files you confirmed are deleted, each with its mockup folder (`.grimoire/plans/<plan-id>/`) if it has one. Each deletion is logged by name in `.grimoire/progress.md`.

## Limits

- It never deletes without your clear yes.
- Separately from `clean`, `grimoire-plan` keeps at most 5 finished plans and removes the oldest extra ones itself. No plan with another status is removed that way.
- Benchmark status: no gain benchmark. See [the benchmark results](../../evals/README.md).

## Full rules

- [`plan-clean.md`](../../skills/grimoire-plan/references/plan-clean.md): the clean steps; [`SKILL.md`](../../skills/grimoire-plan/SKILL.md): how plans are saved.
