# Plan Template

Copy into `.grimoire/plans/YYYYMMDD-NN-<slug>.md` per `SKILL.md`. Replace every `<placeholder>`. Drop optional lines that do not apply.

```markdown
<!-- plan
status: draft
phase: <n of m, or 1 of 1>
-->
# Plan: <title>

_Run or resume: load the grimoire-plan skill, read its `references/plan-execute.md`. Each `Read first` path names its skill._

**Goal:** <one sentence: outcome and why it matters>
**Branch:** <type>/<slug>
**Commits:** one per task on this branch (`T<n>: <summary>`), no push
**Approach:** <chosen option> - <reason>. Rejected: <option> (<reason>)
**Assumptions:** <default you filled in>; <decision made alone, with reason>
**Open:** <high-risk decision nobody could settle>: blocks T<n> (optional)
**Out of scope:** <what this plan will not do>
**UI:** <## Flow, or entry -> screen -> exit>; mockups: <.grimoire/plans/<plan-id>/<screen>.html>; <look decision> (optional)
**Security:** <risk>: covered by T<n> (or `none: <reason>`)
**Previous phase:** <plan path> (optional)
**Next phase:** <plan path> (optional)
**Created:** YYYY-MM-DD HH:MM (timezone)
**Updated:** YYYY-MM-DD HH:MM (timezone)

## Tasks

### [ ] T1. <deliverable>

- Waits on: <task IDs, or none>
- Read first: <paths from the skills folder, e.g. grimoire/references/code-rules.md> (or `none: <reason>`)
- Files: <path> (new | edit)
- Mockup: <path> (UI tasks only)
- Interface: <signature, endpoint, or contract>
- Test: <test name>: <assertion>
- Edge cases: <case>: <expected outcome> (or `none: <reason>`)
- Verify: <command> -> <expected result>

### [ ] T2. <deliverable>

...

## Flow (optional, UI work)

## Review focus

- <risk most likely to bite>: covered by T<n>

## Later phases (optional)

- Phase <n>: <title> - plan it after phase <n-1> ships
```

`<type>`: Conventional Commits type of the main change (feat, fix, refactor, perf, docs, test, chore, ci, build).
Marks and the `Loaded` line, set only by `plan-execute`: `[ ]` open, `[x]` Verify passed, `[!]` stopped.

## Status values

The agent sets each one except `abandoned`, which needs the user's word.

- `draft`: written, not approved.
- `approved`: approved; implementation may start.
- `in-progress`: the first task has started.
- `blocked`: stopped, waiting on the user or an outside fact; report why.
- `done`: every task verified. Counts toward the 5-plan limit.
- `abandoned`: stopped for good.
