# Plan Template

Copy into `.grimoire/plans/YYYYMMDD-NN-<slug>.md` per `references/plan.md`. Replace every `<placeholder>`. Drop optional lines that do not apply.

```markdown
<!-- plan
status: draft
phase: <n of m, or 1 of 1>
-->
# Plan: <title>

_Run or resume: read `references/plan-execute.md`._

**Goal:** <one sentence: outcome and why it matters>
**Branch:** <type>/<slug>
**Commits:** one per task on this branch (`T<n>: <summary>`), no push
**Approach:** <chosen option> - <reason>. Rejected: <option> (<reason>)
**Assumptions:** <default you filled in>; <decision made alone, with reason>
**Open:** <high-risk decision nobody could settle>: blocks T<n> (optional)
**Out of scope:** <what this plan will not do>
**Security:** <risk>: covered by T<n> (or `none: <reason>`)
**Previous phase:** <plan path> (optional)
**Next phase:** <plan path> (optional)
**Next phase by:** <planner | self> (Split only: `self` if the agent that plans runs every phase)
**Created:** YYYY-MM-DD HH:MM (timezone)
**Updated:** YYYY-MM-DD HH:MM (timezone)

## Tasks

### [ ] T1. <deliverable>

- Waits on: <task IDs, or none>
- Files: <path> (new | edit)
- Interface: <signature, endpoint, or contract>
- Reuses: <path>:<function>: <edge it must survive> (or `none`)
- Test: <test name>: <assertion>
- Edge cases: <case>: <expected outcome> (or `none: <reason>`)
- Verify: <command> -> <expected result>

### [ ] T2. <deliverable>

...

## Review focus

- <risk most likely to bite>: covered by T<n>

## Later phases (optional)

- Phase <n>: <title> - plan it after phase <n-1> ships
```

`<type>`: Conventional Commits type of the main change (feat, fix, refactor, perf, docs, test, chore, ci, build).
Marks, set only by `plan-execute`: `[ ]` open, `[x]` Verify passed, `[!]` stopped.

## Status values

The agent sets each one except `abandoned`, which needs the user's word.

- `draft`: written, not approved.
- `approved`: approved; implementation may start.
- `in-progress`: the first task has started.
- `blocked`: stopped, waiting on the user or an outside fact; report why.
- `done`: every task verified. Counts toward the 5-plan limit.
- `abandoned`: stopped for good.
