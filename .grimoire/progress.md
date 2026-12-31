<!-- task-log
git: true
max-completed: 5
prune-to: summary
-->
Latest plan: 20261231-01 (in-progress)

## Active: grimoire-perf skill, routing, docs, and skill map

**Started:** 2026-12-31 19:15 WIB
**Goal:** a grimoire-perf skill that other skills route to, plus docs, README, and a Mermaid skill map.
**Plan:** .grimoire/plans/20261231-01-grimoire-perf.md
**Next:** T5

### Decisions

- Plan approved by Gilang (2026-12-31)
- Ruling: area files carry the framework-version note so routing skips SKILL.md (2026-12-31)

### Log

- 2026-12-31 19:15: branch feat/grimoire-perf from development 9127483
- 2026-12-31 19:35: T1 grimoire-perf 0.1.0, 23333 B; check-skills pass
- 2026-12-31 19:45: T2 routing in grimoire 0.26.1, debug 0.1.1, ui 0.1.1; check-skills and test-hooks pass
- 2026-12-31 19:50: T3 grimoire-plan 0.1.4 Read first names grimoire-perf; check-skills pass
- 2026-12-31 20:05: T4 guide, OpenCode command, installation, credits, related guides; test-hooks pass

## Done: Split plan out of grimoire into grimoire-plan

**Completed:** 2026-12-30 22:16 WIB | **Started:** 2026-12-30 22:08 WIB
**Summary:** New skill `grimoire-plan` 0.1.0, `grimoire` 0.26.0 (description 891 -> 698 chars), docs, `lifecycle` merged into `lifecycle-reads` with K4, `orders` removed, new `plan-gate` fixtures; per `.grimoire/plans/20261230-01-split-grimoire-plan.md`.

Open: `plan-gate` has only pilots (Opus one-turn; two Haiku cloud pilots not valid because the benchmark request reached every agent); a clean `make bench` run and the PR wait for Gilang; K3 misses approval asks worded as statements; 10 done plans are kept, over the 5-plan limit.

## Done: Read-first files and a load record per plan task

**Completed:** 2026-12-24 14:10 WIB | **Started:** 2026-12-24
**Summary:** `grimoire` 0.21.0: plan tasks carry `Read first`, plan-execute writes `Loaded` (+1169 B, +1.7%); new `lifecycle-reads` fixture.

Open: the eval was not run (no signed-in CLI here), so the gain is NOT PROVEN.

## Done: grimoire-study skill

**Completed:** 2026-12-24 09:40 WIB | **Started:** 2026-12-24
**Summary:** New separate skill `grimoire-study` 0.1.4 (12564 B, ~3141 est. tokens) plus docs, per `.grimoire/plans/20261224-01-grimoire-study.md`; `scripts/check-skills.sh` and `make test-hooks` passed.
Bench: fixtures `study-resume` and `study-save` added; subagent pilot on Opus gave `study-save` +3.7 (bar 4) and `study-resume` -0.3, see `evals/evidence/study-pilot/`.
Open: `make bench` on Haiku, `skills-ref` validation, and the per-tool smoke test are not run yet; 7 done plans are kept, over the 5-plan limit.

## Done: Split README into a landing page and docs

**Completed:** 2026-12-14 15:36 WIB | **Started:** 2026-12-14 15:20 WIB
**Summary:** README cut from 438 to about 100 lines; 8 guides with flows in `docs/skills/`, plus install, architecture, credits, and contributing docs.

Open: the default install gives v0.1.0, which has no grill mode or `ui-design`; the new README needs a new release.

## Done: Grill mode for plan and ui-design

**Completed:** 2026-12-14 14:11 WIB | **Started:** 2026-12-14 14:00 WIB
**Summary:** Added opt-in grill mode (`grill.md`, `grimoire` 0.14.0) to `plan` and `ui-design`; smoke check passed on explicit calls, Haiku auto-trigger stays weak.

## Done: Fix findings from the full grimoire skill review

**Completed:** 2026-12-01 11:01 +07 | **Started:** 2026-12-01 10:57 +07
**Summary:** Completed T1-T8 in `.grimoire/plans/005-review-fixes.md` (`grimoire` 0.5.0 -> 0.6.0, 26140 -> 26636 B, +1.9%); `scripts/check-skills.sh` and `make test-hooks` passed.

## Done: grimoire security sub-command

**Completed:** 2026-12-01 +07 | **Started:** 2026-11-30 +07
**Summary:** Benchmarked plan-time and final-diff security steps on weak models (plan 004-security-bench.md); study gates failed, so security branches were archived locally without merging to development.
