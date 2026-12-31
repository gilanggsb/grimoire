<!-- plan
status: done
phase: 1 of 1
-->
# Plan: New grimoire-perf skill, routing from other skills, docs, and a skill map

_Run or resume: load the grimoire-plan skill, read its `references/plan-execute.md`. Each `Read first` path names its skill._

**Goal:** grimoire covers performance (memory leaks, unbounded growth, re-renders, N+1, slow paths) in one place: a new `grimoire-perf` skill that other skills route to, so agents prevent problems while coding, investigate slowness with numbers, and audit a repo on request.
**Branch:** feat/grimoire-perf (from `development` 9127483)
**Commits:** one per task on this branch (`T<n>: <summary>`), no push
**Approach:** standalone skill on the grimoire-security pattern: short `SKILL.md`, one reference per area, other skills name it "if installed". Rejected: a reference inside code-rules only (no investigation or audit, and the checklist would not fit the 10% growth cap of `code-rules.md`); extending grimoire-debug only (prevention would not reach normal coding).
**Decisions (grill, 2026-12-31):** 1c: checklist, investigation of slowness and memory growth, and a repo audit on request. 2a: code-rules reads the area checklist on its own when a change touches loops, queries, lists, listeners, timers, caches, or jobs. 3b: generic rules plus one-line examples for common framework traps. 4b: examples cover stable patterns only; the agent checks the project's framework version and, on a mismatch, reads the official docs once. 5a: a hang or infinite loop stays in grimoire-debug; debug routes "slow or memory grows, no failure" to grimoire-perf. 6b: no project budget means public defaults, marked as defaults. Gilang added (2026-12-31): update related docs, the root README, and a Mermaid diagram of how the skills relate.
**Assumptions:** Ruling: PR #31 merged first, so development was merged into this branch and the versions became grimoire-plan 0.2.1 and grimoire-ui 0.1.2 (both were bumped by PR #31) - cost if wrong: two version lines (2026-12-31). Ruling: area files repeat the framework-version note in their first line, so code-rules can route to `general.md` plus one area file without loading `SKILL.md` - cost if wrong: one line per file to drop (2026-12-31). References: `general.md` (bounds, retries, caches, timeouts, default budgets), `backend.md`, `frontend.md`, `mobile.md`, `data.md`, `investigate.md`, `audit.md`; default budgets: web Core Web Vitals "good" (LCP, INP, CLS), mobile 16 ms per frame at 60 Hz; backend has no public default, so investigation compares before/after numbers, values re-checked on web.dev and platform docs in T1 with no project names in queries; audit report at `.grimoire/perf/audit.md`, overwritten each run, like grimoire-security; investigation writes no case file, lessons go to `self-learn`; MUST 9 and resource cleanup stay in code-rules as the fallback; code-rules still optimizes beyond MUST 9 only for a stated budget (the defaults serve investigation and audit); grimoire-refactor and grimoire-security unchanged; versions: grimoire-perf 0.1.0, grimoire 0.26.1, grimoire-debug 0.1.1, grimoire-ui 0.1.1, grimoire-plan 0.1.4; repo stays `[Unreleased]`.
**Open:** PR #31 (plan-ui) edits `grimoire-plan/SKILL.md`, `docs/architecture.md`, `docs/skills/grimoire-plan.md`, and `CHANGELOG.md`; whichever merges second rebases. T3 holds the only grimoire-plan edit so it can move alone.
**Out of scope:** running benchmarks (needs Gilang's yes, it spends quota); a new eval fixture; changes to grimoire-refactor or grimoire-security; push, PR, and release.
**Security:** web search for framework docs could leak project details: T1 rule keeps project names, paths, and hosts out of queries, as plan-tasks does.
**Created:** 2026-12-31 18:20 (WIB)
**Updated:** 2026-12-31 21:15 (WIB)

## Tasks

### [x] T1. `grimoire-perf` skill

- Waits on: none
- Read first: none: skill text only (rules in AGENTS.md)
- Files: skills/grimoire-perf/SKILL.md (new), skills/grimoire-perf/references/{general,backend,frontend,mobile,data,investigate,audit}.md (new), CHANGELOG.md
- Interface: description = what, "Use when" (slow, laggy, high memory, memory leak, growing memory, re-render, N+1, bundle size, startup time, performance review or audit, budget, invokes grimoire-perf), "Not for" (hang, crash, or infinite loop: grimoire-debug; failure with unknown cause: grimoire-debug; security: grimoire-security; refactor). `SKILL.md`: override line; with and without grimoire; three modes: check (area checklist while coding, plan, or review), investigate (measure, profile, one fix, before/after numbers), audit (on request only, report file, end line, `Not run`); budget order: user, project, defaults in `general.md`; framework rule 4b; routing line per reference. Area files: the checklist items from the Dec 31 list, each with a one-line framework example where a common trap exists (React, Vue, Flutter, React Native, Android, iOS, SQL ORMs).
- Test: doc-only, the Verify commands serve as the test.
- Edge cases: perf installed without grimoire: fallback keeps scope, evidence, and no unasked dependency; project budget set: it wins over defaults; framework version newer than an example: agent reads official docs once and says so; symptom is a hang: hand off to grimoire-debug; audit over 100 findings: Low listed as a count per area.
- Size budget: `SKILL.md` under 6,000 B; each reference under 6,000 B; CHANGELOG states bytes, est. tokens, and % (new skill: % n/a).
- Verify: `scripts/check-skills.sh` -> all pass; `python3 -c` description length -> < 1,024; `grep -c "grimoire-debug" skills/grimoire-perf/SKILL.md` -> >= 1
- Loaded: references/plan-execute.md (grimoire-plan), references/task-log-template.md, references/code-rules.md (earlier); skills: none

### [x] T2. Routing from grimoire, grimoire-debug, and grimoire-ui

- Waits on: T1
- Read first: none: skill text only
- Files: skills/grimoire/SKILL.md, skills/grimoire/references/code-rules.md, skills/grimoire/references/code-rules-review-checklist.md, skills/grimoire-debug/SKILL.md, skills/grimoire-ui/references/review.md, skills/grimoire-ui/SKILL.md (version only), CHANGELOG.md
- Interface: grimoire routing line "slowness, memory growth, or a performance review or audit: use grimoire-perf if installed" and "performance" in its Not for; code-rules MUST 9 adds "touches loops, queries, lists, listeners, timers, caches, or jobs: read the matching grimoire-perf area file before the first edit, if installed"; review checklist gets a Performance item that applies the same area file to such diffs; debug: Not for "slow or memory grows with no failure (grimoire-perf)", and one line in step 1 that hands those symptoms over while hangs and infinite loops stay; ui review: lists, images, and re-renders use the grimoire-perf front-end or mobile file if installed.
- Test: doc-only, the Verify commands serve as the test.
- Edge cases: grimoire without grimoire-perf: MUST 9 still applies and nothing else loads; a diff with no loop, query, list, listener, timer, cache, or job: no perf file loads.
- Size budget: existing files grow at most 10%: `code-rules.md` <= +666 B, `code-rules-review-checklist.md` <= +223 B, `grimoire/SKILL.md` <= +345 B, `grimoire-debug/SKILL.md` <= +652 B, `grimoire-ui/references/review.md` <= +211 B.
- Verify: `scripts/check-skills.sh` -> all pass; `make test-hooks` -> pass; `grep -rln "grimoire-perf" skills/grimoire skills/grimoire-debug skills/grimoire-ui` -> 5 files (revised: the plan counted the two code-rules files as one)
- Loaded: references/code-rules.md (earlier), references/code-rules-review-checklist.md; skills: none

### [x] T3. Routing from grimoire-plan

- Waits on: T1
- Read first: none: skill text only
- Files: skills/grimoire-plan/SKILL.md, CHANGELOG.md
- Interface: step 4 Read first rule adds "touches loops, queries, lists, listeners, timers, caches, or jobs: also the matching `grimoire-perf/references/<area>.md` if installed".
- Test: doc-only, the Verify commands serve as the test.
- Edge cases: PR #31 merged first: rebase this task onto it and keep its wording.
- Size budget: `grimoire-plan/SKILL.md` <= +726 B.
- Verify: `scripts/check-skills.sh` -> all pass (it checks cross-skill paths exist)
- Loaded: none (earlier files only); skills: none

### [x] T4. Guide page, OpenCode command, and related docs

- Waits on: T2, T3
- Read first: none: docs only
- Files: docs/skills/grimoire-perf.md (new), opencode/commands/grimoire-perf.md (new), docs/installation.md, docs/skills/code-rules.md, docs/skills/grimoire-debug.md, docs/skills/grimoire-ui.md, docs/skills/grimoire-plan.md, docs/credits.md, CHANGELOG.md
- Interface: guide page in the grimoire-security page layout (when to use, try it, Mermaid flow of check, investigate, and audit, what you get); installation: skill lists, OpenCode command list, invocation lines; each related guide gets one line on when it hands off to grimoire-perf; credits name the public sources of the default budgets.
- Test: doc-only, the Verify commands serve as the test.
- Edge cases: none: text only.
- Verify: `grep -c "grimoire-perf" docs/installation.md` -> >= 3; `make test-hooks` -> pass
- Loaded: none; skills: none

### [x] T5. Root README and architecture, with the skill map

- Waits on: T4
- Read first: none: docs only
- Files: README.md, docs/architecture.md, CHANGELOG.md
- Interface: README: counts become seven separate skills and eight in all, a `grimoire-perf` row in Separate skills ("Not proven yet"), and a new "How the skills fit together" section with a small Mermaid flowchart: grimoire (code-rules, task-log, self-learn, init, grill) at the center; grimoire-plan, grimoire-ui, grimoire-debug, grimoire-refactor, grimoire-security, and grimoire-perf load or route to it; code-rules routes to plan, debug, ui, perf, and offers security; debug and perf hand off to each other; grimoire-study stands alone. Architecture: same counts, a fuller version of the map with edge labels (loads, routes, offers, hands off), and token-cost rows for perf check, investigate, and audit from `scripts/check-skills.sh`.
- Test: doc-only, the Verify commands serve as the test.
- Edge cases: a Mermaid syntax error shows raw text on GitHub: check both diagrams render in the branch preview.
- Verify: `grep -c "mermaid" README.md` -> 2; every edge in the map matches a routing line found by `grep -rn "grimoire-" skills`; Mermaid preview renders (manual, by Gilang or on the PR page) (revised: all five Mermaid blocks in README, architecture, and the guide also pass `mermaid.parse` from mermaid 11 in a scratch folder)
- Loaded: none; skills: none

## Review focus

- Token cost on normal coding: a change with no perf trigger must load nothing new: covered by T2.
- Trigger overlap between grimoire-perf and grimoire-debug: covered by T1 and T2.
- Framework examples going stale: covered by T1 (rule 4b).
- Conflict with PR #31: covered by T3.

## Later phases (optional)

- Phase 2: eval fixture for a leak or N+1 case and a `make bench` run on Claude Haiku, after Gilang approves the quota.
