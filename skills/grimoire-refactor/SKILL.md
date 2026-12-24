---
name: grimoire-refactor
description: Behavior-preserving refactoring and simplification of existing code. It maps current behavior, locks it with tests, changes one step at a time with every existing test unchanged, and proves nothing moved. Use when the user asks to refactor, simplify, clean up, tidy, untangle, or reduce nesting or complexity in working code, remove duplication or dead code, extract or rename functions, or make code easier to read without changing what it does. Not for new features, bug fixes, performance tuning, or reformatting a whole repo; use the grimoire skill (code-rules, debug, plan) for those.
license: MIT
metadata:
  version: "0.1.1"
---

# Grimoire Refactor

Project and user instructions override this skill.

## Scope

1. Target: the code the user named. If none is named, the code changed on the current branch or diff. Ask only if neither exists.
2. Code outside the target stays as is, even when it is messy. List it under "Not touched".
3. Refactor only. No feature, fix, or behavior change in the same diff. A bug you find keeps its behavior; report it. Fix it only if the user asks, as a separate step with its own test.
4. More than 3 files, an exported name, a public API, or a data format: write a plan first (phases, a check per phase, rollback; the `plan` sub-command of `grimoire` if installed) and wait for approval.

## Steps

1. Load the rules. If the `grimoire` skill is installed, load it now and read its `code-rules` reference before any other step. Apply its rules to the target in Scope. Say in the report that you read it.
2. Understand before you edit. Read the target, its tests, and every caller: search the name, exports, string or dynamic lookups, and tests. Write a short behavior map: inputs, outputs, errors (type, message, and when raised), side effects and their order.
3. Lock the behavior. Run the existing tests; they must pass before the first edit. For each item in the map that no test covers, add a characterization test that passes on the current code. Use the edge values in `references/refactor-checks.md`.
4. Change in small steps. One kind of change per step: extract, rename, inline, guard clause, merge duplicates, remove dead code. Run the tests after each step. If a step fails, revert the step, never the test.
5. Verify. Run the tests, linter, and type check after the last edit. Read `references/refactor-checks.md` and compare old and new on its edge values.
6. Report in the format in `references/refactor-checks.md`.

## MUST

1. Existing tests stay unchanged: no edit, delete, rename, skip, or looser assertion. A test that needs a change means behavior changed: revert that step, or stop and ask.
2. No weakening: no new lint or type suppression, skip, xfail, broad catch, or lowered threshold.
3. Same public surface: names, signatures, defaults, return types, error types and messages, and side-effect order, unless the user asked.
4. No new dependency, layer, or pattern (class, registry, strategy, factory, config) unless it removes duplication that exists now. Else list it as "considered, not built".
5. Delete dead code only after a search finds no caller, including exports, string lookups, reflection, config, and tests. If unsure, keep it and report it.
6. Keep guard code (error handling, odd checks, retries) unless you can say why it is not needed. If the reason is unclear, read git log or blame first.
7. Evidence: list commands run and their results. Never claim a pass without output. Stop after 3 failed tries on one step and report.
8. No commit, push, or pull request unless the user asks.

## What simpler means

- Easier to read beats fewer lines. No nested ternaries, dense one-liners, or tricks.
- Follow the project's style and lint limits. If none: nesting about 3 levels, functions under about 50 lines.
- Do not merge unrelated jobs into one function. Do not inline a helper whose name explains a concept.
- Delete comments that restate the code; keep comments that explain why.

## Reference files

- Read `references/refactor-checks.md` when you add characterization tests, verify a step, or write the final report.
