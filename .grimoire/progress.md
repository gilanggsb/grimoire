<!-- task-log
git: true
max-completed: 5
prune-to: summary
-->
Latest plan: 20261214-02 (in-progress)

## Active: Split README into a landing page and docs

**Started:** 2026-12-14 15:20 WIB
**Goal:** Short README, plus one guide with a flow per sub-command in `docs/skills/`.
**Plan:** .grimoire/plans/20261214-02-readme-split.md
**Next:** first open task in the plan

### Decisions

- Untracked files that existed before the plan stay untouched: the user approved it (2026-12-14)

## Done: Grill mode for plan and ui-design

**Completed:** 2026-12-14 14:11 WIB | **Started:** 2026-12-14 14:00 WIB
**Summary:** Added opt-in grill mode (`grill.md`, `grimoire` 0.14.0) to `plan` and `ui-design`; smoke check passed on explicit calls, Haiku auto-trigger stays weak.

## Done: Fix findings from the full grimoire skill review

**Completed:** 2026-12-01 11:01 +07 | **Started:** 2026-12-01 10:57 +07
**Summary:** Completed T1-T8 in `.grimoire/plans/005-review-fixes.md` (`grimoire` 0.5.0 -> 0.6.0, 26140 -> 26636 B, +1.9%); `scripts/check-skills.sh` and `make test-hooks` passed.

## Done: grimoire security sub-command

**Completed:** 2026-12-01 +07 | **Started:** 2026-11-30 +07
**Summary:** Benchmarked plan-time and final-diff security steps on weak models (plan 004-security-bench.md); study gates failed, so security branches were archived locally without merging to development.
