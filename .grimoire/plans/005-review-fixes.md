<!-- plan
status: done
phase: 1 of 1
-->
# Plan: Fix findings from the full grimoire skill review

**Goal:** Fix bounded-file gaps, contradictions, unreachable routes, and doc drift found in the 2026-12-01 review, so agents follow one clear rule set.
**Branch:** fix/review-fixes
**Approach:** Small native edits per topic, one version bump at the end. Rejected: a separate cleanup skill (its description loads every session and may auto-trigger).
**Assumptions:** "When in doubt, track" stays (user: shows current progress). Cap for Archived is 25 lines. Unreachable-user rule: wait for approval only when the decision is critical; otherwise decide, weigh all aspects, record the reason.
**Out of scope:** Low-severity duplicate-text cuts; install.sh notes; README hardcoded byte numbers.
**Created:** 2026-12-01
**Updated:** 2026-12-01

## Tasks

All tasks: CODER = native.

### T1. Cap Archived section at 25 lines

- Waits on: none
- Files: skills/grimoire/references/task-log-template.md (edit), skills/grimoire/references/task-log-maintenance.md (edit)
- Rule: Archived holds at most 25 lines; drop the oldest when adding a new one. State the cap and the line format in maintenance only; template points to it.
- Verify: scripts/check-skills.sh -> pass

### T2. One canonical unreachable-user rule

- Waits on: none
- Files: references/plan.md (canonical), references/plan-execute.md, references/code-rules.md, references/code-rules-edge-cases.md (edit)
- Rule: critical or hard-to-reverse decision -> wait for approval (draft plan: do not implement, record, report blocked). Otherwise decide alone after weighing all aspects, record the reason in Assumptions, or in the final report when no plan file exists.
- Other files: one-line pointer to plan.md, no restated rule.
- Verify: grep shows the rule text only in plan.md; check-skills passes

### T3. Route maintenance for create/locate progress.md

- Waits on: none
- Files: skills/grimoire/SKILL.md (edit), references/task-log.md (edit)
- Rule: the task-log-maintenance.md route also covers creating or locating .grimoire/progress.md (mkdir, legacy PROGRESS.md migration, monorepo).
- Verify: check-skills passes

### T4. Tool-neutral description

- Waits on: none
- Files: skills/grimoire/SKILL.md (edit)
- Rule: description no longer says "run as /grimoire"; slash example stays in the body only. Keep trigger terms.
- Verify: check-skills passes; description <= 1024 chars, one line

### T5. Fix doc drift

- Waits on: none
- Files: README.md (edit), CHANGELOG.md (edit)
- Rule: README enforcement claims match what scripts/check-skills.sh checks; fix anchors "#tested" and "#proof-of-token-efficiency"; merge the two "### Added" under [Unreleased].
- Verify: anchors match headings; one "### Added" under [Unreleased]

### T6. Update .grimoire/progress.md

- Waits on: none
- Files: .grimoire/progress.md (edit)
- Rule: move the fully ticked Active entry to Done; fix stale version and plan references to match the repo; add plan 005 as Active.
- Verify: content matches repo state

### T8. Add `abandoned` status and explicit-only `clean` sub-command

- Waits on: T3, T4 (same SKILL.md)
- Files: skills/grimoire/SKILL.md (edit), references/plan-template.md (edit), references/clean.md (new), README.md (edit)
- Rule: new status `abandoned`. `clean` lists `draft`, `replaced`, `abandoned` plans, deletes only after user confirms. Runs only on explicit invocation; description does not list it as a trigger.
- Verify: clean.md routed from SKILL.md; check-skills passes

### T7. Version bump and changelog

- Waits on: T1-T5, T8
- Files: skills/grimoire/SKILL.md (edit), CHANGELOG.md (edit)
- Rule: metadata.version 0.5.0 -> 0.6.0; CHANGELOG entry with byte, est. token, and % delta from check-skills output.
- Verify: check-skills passes; git hooks pass

## Review focus

- Rule drift between plan.md and pointers: covered by T2
- SKILL.md edited by T3, T4, T8, T7 in sequence: run in plan order
