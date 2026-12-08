<!-- plan
status: done
phase: 1 of 2
-->
# Plan: grimoire memory, phase 1 pilot eval

**Goal:** Measure whether pre-written project memory helps a coding agent (success, tokens, cost) before we build any memory skill. Phase 2 (the skill) starts only if the pilot gates pass.
**Branch:** feat/grimoire-memory
**Approach:** A paired, pre-registered pilot. Same tasks, same seeds, different memory arms. Deterministic graders in the SWE-bench style (FAIL_TO_PASS and PASS_TO_PASS). Staged: an oracle arm first, as an upper bound. Rejected: building the skill first (no evidence yet, see E1 and E2); an LLM judge as the primary grader (bias, needs kappa validation); one run per task like the AGENTS.md study (no error bars).
**Assumptions:** Claude Code with a pinned model is the only tool in the pilot. Tasks are synthetic, so they cannot be in training data. The pilot detects only large effects: about 25-30 points on success with 12 tasks x 3 seeds (M1). Token effects are easier to detect, since they are continuous.
**Out of scope:** Phase 2 (the memory skill), the commit-trailer layer arm, other tools, write-compliance tests (they need the skill; see phase 2).
**Created:** 2026-11-26
**Updated:** 2026-11-27

## Evidence and method sources

| ID | Source | Used for |
|---|---|---|
| E1 | Gloaguen et al., Evaluating AGENTS.md, arXiv 2602.11988 | Arms none vs file; cost in USD and steps. Generic context files: no gain, about +20% cost. |
| E2 | MemUse, Delivered Not Used, arXiv 2611.01718 | Memory delivered is not memory used: audit reads and use per run. Harmful-memory category. |
| E3 | RepoReuse, arXiv 2609.35357 | 50.8% duplication by turn 5, and tests miss it: reuse tasks need a reuse check. |
| M1 | Miller, Adding Error Bars to Evals, arXiv 2411.00640 | Paired differences per task, seeds averaged per task (never pooled as independent runs), and a power formula. |
| M2 | Fagerland et al. 2013 (McNemar), PMC3898531 | Exact or mid-p McNemar on discordant pairs when b+c < 25. |
| M3 | tau-bench, arXiv 2406.12045 | pass^3 for reliability, at least 3 trials per task. |
| M4 | SWE-bench Verified harness | Hidden FAIL_TO_PASS and PASS_TO_PASS tests; the agent never sees them. |
| M5 | LongMemEval arXiv 2410.10813; MemoryAgentBench arXiv 2507.05257 | Oracle arm as an upper bound; distractor and conflicting-fact arms. |
| M6 | Anthropic prompt-caching and Claude Code headless docs | Report input, cache-write, cache-read, and output tokens apart, plus `total_cost_usd`, turns, and duration. |

## Pilot design

**Fixture:** One synthetic Python repo, about 40 files, with a plain git history. A tiny repo would hide the benefit: Graphify measured about 1x token savings on 6 files.

**Tasks:** 12 tasks in 3 kinds, 4 of each. In every task, the needed fact can be found in the repo with effort, so the N arm can still solve it. Memory should only save the search.

- Bug recurrence: a sibling bug with the same root cause as an older fix. The old fix is visible only by reading code or history.
- Reuse: a feature needs logic that an existing helper deep in the repo already has.
- Decision or convention: a task where a documented project decision (in an old doc deep in the repo) picks one of two valid designs.

**Arms:** Every arm has the same `AGENTS.md` and `CLAUDE.md` line: "Project notes are in `.grimoire/memory/`. Grep them by keyword or path before you debug or add a feature." Every arm has the same memory file names; only the contents differ. This controls for the instruction itself.

| Arm | Memory contents | Stage |
|---|---|---|
| N | Empty memory files | A and B |
| O | Oracle: only the one entry relevant to the task (a pointer, never the fix code) | A |
| R | Realistic: one fixed corpus of about 25 entries (12 relevant plus distractors) | B |
| S | Stale: the R corpus, with the relevant entry outdated or wrong for 4 of the tasks | B |

**Runs:** 3 seeds per task and arm. Run order is randomized across task, arm, and seed, so drift and cache effects spread evenly. Each run uses a fresh process and a fresh workdir, the model ID is pinned, and Claude Code auto memory is off.
- Stage A: 12 tasks x {N, O} x 3 = 72 runs.
- Stage B: 12 x {R} x 3 plus 4 x {S} x 3 = 48 runs. It reuses the N runs from stage A.

**Pass for one run (deterministic, no LLM judge):** the hidden FAIL_TO_PASS tests pass, the PASS_TO_PASS tests pass, and the task check passes:
- Reuse tasks: the helper is imported, and no second implementation exists (AST check).
- Decision tasks: the chosen design matches the decision.

## Metrics and tests (pre-registered)

- P1, primary, success: per-task pass rate over 3 seeds. Paired bootstrap 95% CI over the 12 tasks (10,000 resamples). Exact McNemar on discordant task pairs (majority pass per task).
- P2, primary, cost: per-task median of non-cache tokens (input + cache write + output) and of `total_cost_usd`. Paired log-ratio, arm vs N. Bootstrap 95% CI and a Wilcoxon signed-rank test. Cache-read tokens are reported apart as a secondary metric. They made up about 92% of total tokens in calibration and are billed at 0.1x, so they would swamp the signal. Changed on 2026-11-27, before any stage run.
- Holm correction across P1 and P2.
- Secondary: pass^3, turns, wall time, and each token type apart.
- Memory read: the transcript shows a read or grep of `.grimoire/memory/`.
- Memory use: the agent read the relevant entry and touched the path it points to.
- Harm: a task that passes in N but fails in the arm (majority over seeds).
- Manual spot check of 20 runs against the deterministic labels. Report the agreement.

## Gates (fixed before any run)

- G0 infra:
  - Each reference solution passes all checks, and each untouched fixture fails its FAIL_TO_PASS tests.
  - 1 calibration run per arm finishes without harness errors and gives a cost per run. Report the projected cost before stage A.
  - Drop a task only if N and O both score 0/3. Report each dropped task.
- G1 oracle (after stage A): go to stage B only if O beats N on P1 (CI lower bound above 0) or on P2 (log-ratio CI upper bound below log 0.75, meaning at least 25% fewer non-cache tokens), and harm is at most 1 task. Otherwise stop: memory does not help even in ideal form, so phase 2 is cancelled.
- G2 realistic (after stage B): go to phase 2 only if R keeps at least half of the oracle gain on the metric that passed G1, with a CI that excludes 0, and S causes harm in at most 1 of its 4 tasks. Otherwise report "no useful effect at this size" and stop.

## Tasks

### T1. Pilot runner

- CODER: opencode
- Waits on: none
- Files: evals/memory-pilot/run.sh (new), evals/memory-pilot/setup.sh (new), evals/memory-pilot/schedule.py (new), Makefile (edit). The existing pricing bench is not touched.
- Interface: `make pilot-memory STAGE=A|B SEEDS=3`. `schedule.py` writes a randomized run list (task, arm, seed) with a fixed RNG seed into results/. Each run: fresh workdir from the fixture at a task tag, arm memory files copied in, `claude -p` with a pinned `--model` and `--output-format stream-json`, auto memory off. Output: `evals/memory-pilot/results/<stamp>/<task>-<arm>-<seed>/` with transcript.jsonl, run.diff, grade.json. `--dry-run` prints the schedule only. `CALIBRATE=1` runs 1 task per arm.
- Edge cases: the agent exits non-zero: grade anyway, and mark `agent_error`. A run folder already exists: skip it, so a stopped stage can resume.
- Verify: `make pilot-memory STAGE=A --dry-run` -> 72 lines, every (task, arm, seed) exactly once.

### T2. Usage parser and statistics

- CODER: opencode
- Waits on: none
- Files: evals/memory-pilot/usage.py (new), evals/memory-pilot/stats.py (new), evals/memory-pilot/test_stats.py (new). Python stdlib only.
- Interface:
  - `usage.py <run-dir>` -> usage.json `{input, cache_write, cache_read, output, total_tokens, cost_usd, turns, duration_ms, memory_read}`, from the stream-json `result` and `usage` events.
  - `stats.py <results-dir> --stage A|B` -> report.md and report.json with P1, P2, the secondary metrics, Holm-adjusted p-values, and the gate verdicts G1 and G2. It implements: paired bootstrap (fixed seed), exact McNemar, exact Wilcoxon signed-rank for n at most 20 (normal approximation above), pass^k, and Holm.
- Test: `test_stats.py` checks McNemar 0-vs-6 -> p = 0.03125; a known Wilcoxon example; pass^3 with c=2, n=3 -> 0; bootstrap determinism with a fixed seed; usage totals from a small sample transcript.
- Verify: `python3 -m unittest evals/memory-pilot/test_stats.py` -> all pass.

### T3. Fixture repo and bug-recurrence tasks

- CODER: opencode
- Waits on: none
- Files: evals/memory-pilot/fixture/ (new, about 40 files, with a build script that creates the git history), evals/memory-pilot/tasks/bug-1..4/ (new: prompt.md, hidden FAIL_TO_PASS and PASS_TO_PASS tests, check.py, reference patch)
- Interface: `fixture/build.sh <dest>` creates the repo with its history and one tag per task. Prompts never mention memory, notes, or Grimoire.
- Edge cases: a hidden test leaks into the workdir: build.sh must keep the tests outside the repo.
- Verify: for each task, the reference patch passes all checks and the untouched repo fails FAIL_TO_PASS.

### T4. Reuse and decision tasks

- CODER: opencode
- Waits on: T3
- Files: evals/memory-pilot/tasks/reuse-1..4/, evals/memory-pilot/tasks/decision-1..4/ (new, same layout as T3); fixture edits for the helpers and the decision docs
- Interface: `check.py` for reuse tasks does an AST scan for a second implementation of the helper logic. `check.py` for decision tasks checks the chosen design.
- Verify: same as T3, for all 8 tasks.

### T5. Memory arms and leakage check

- CODER: native
- Waits on: T3, T4
- Files: evals/memory-pilot/arms/N/, O/<task>/, R/, S/ (new memory files); evals/memory-pilot/arms/check_leak.py (new)
- Interface: entry format with ID, Keywords, Paths, and 1-3 lines of text. Oracle entries are pointers and facts, never fix code. `check_leak.py` fails if any entry contains a line from a reference patch.
- Verify: `python3 evals/memory-pilot/arms/check_leak.py` -> no leaks; the R corpus has 12 relevant entries plus at least 12 distractors.

### T6. Validation, calibration, and pre-registration doc

- CODER: native
- Waits on: T1, T2, T5
- Files: evals/memory-pilot/README.md (new), with the design, metrics, gates, and how to run it
- Interface: check G0 on all tasks. Run calibration (`CALIBRATE=1`, 3 runs, needs the user's OK). Write the projected stage A cost in the README. Commit the README before stage A as the pre-registration.
- Verify: G0 is green for all 12 tasks; the calibration runs have usage.json with cost_usd.

### T6b. Raise tasks to medium difficulty

- CODER: native
- Waits on: T6 (diagnostic calibration runs)
- Files: evals/memory-pilot/fixture/ and evals/memory-pilot/tasks/ for the tasks that are too easy, plus the matching entries in arms/ (edit)
- Interface: for each task that N passes fast, move the needed fact away from the symptom (another subpackage, a name that does not match). Add a plausible trap near the symptom, such as a similar but wrong helper, a local fix that passes the visible tests but fails the hidden ones, or an example of the opposite design. Make the correct fix depend on a non-local rule. Keep the fact discoverable with effort. Update the memory entries and paths so `check_leak.py` stays green.
- Difficulty calibration (paid, needs the user's OK): run N 2 times per task (24 runs). Target an N pass rate of about 30-70% per task, or N that passes only with high non-cache tokens or turns. Replace a task that is still trivial after one rework round, and report it.
- Verify: `make pilot-memory-validate`, `check_leak.py`, `make pilot-memory-test`, and `make check` pass; a calibration table per task shows N pass, non-cache tokens, and turns.

### T6c. Non-cache token metric in stats.py

- CODER: native
- Waits on: T6
- Files: evals/memory-pilot/usage.py, stats.py, test_stats.py (edit)
- Interface: usage.json adds `noncache_tokens` = input + cache_write + output. P2 uses noncache_tokens and cost_usd. cache_read is reported as a secondary metric. G1 and G2 token rules use noncache_tokens.
- Verify: unit tests are updated for the new field and the P2 source; `make pilot-memory-test` passes.

### T7. Run stage A and report G1

- CODER: native
- Waits on: T6
- Files: evals/memory-pilot/results/ (git-ignored); a summary in evals/memory-pilot/README.md
- Interface: ask the user before the run (72 paid runs, with the projected cost from T6). Run stage A, then `stats.py --stage A`. Report P1, P2, harm, the 20-run spot check, and the G1 verdict.
- Verify: report.md exists, and its numbers match report.json.

### T8. Run stage B and report G2 (only if G1 passes)

- CODER: native
- Waits on: T7 with G1 passed
- Files: same as T7; CHANGELOG.md entry with the pilot results
- Interface: ask the user before the run (48 paid runs). Run stage B, then `stats.py --stage B`. Report the G2 verdict and recommend for or against phase 2.
- Verify: report.md shows the G2 verdict with its CIs.

### T9. Close the study (G1 failed)

- CODER: native
- Waits on: T7 with G1 failed
- Files:
  - This plan: status `done`, plus a results section.
  - CHANGELOG.md: an entry under [Unreleased] with the stage A results and the decision.
  - evals/.gitignore: add `__pycache__/`.
  - evals/memory-pilot/README.md: a stage A results summary, the deviation note (22 runs re-run after a rate limit), and how to retry an infra-marked run (move its folder aside first).
- Content:
  - Results: O vs N, P1 +13.9 pts, CI (-5.6, +36.1), McNemar p=0.625. P2 non-cache -1.7%, CI (-3.6%, +0.4%). Cost -5.3%, CI (-7.8%, -2.6%). Harm 1. Stage A cost $10.22.
  - Decision: stage B and phase 2 are cancelled; no memory skill. For large repos or project memory, point users to an external tool as an optional companion (README only, not in a skill).
- Verify: make check and make pilot-memory-test pass.

## Phase 2 (planned only if G2 passes)

The memory skill: layered design (grep-only `.grimoire/memory/` with Keywords and Paths, commit trailers, `WHY:` comments). Its write-compliance eval and the trailer-layer arm come in phase 2. The pilot results set which layers are worth building.

## Review focus

- Ceiling effect: N already passes the small tasks, so P1 shows nothing. Covered by P2 (non-cache tokens), the 40-file fixture, and T6b difficulty calibration (target N pass rate of about 30-70%).
- Leakage: oracle memory holds the fix. Covered by T5 `check_leak.py`.
- Peeking: no stopping for efficacy mid-stage. Stop only for harm or harness errors.
- Small n: report CIs and say that only large effects are detectable.

## Results

Stage A (72 runs, O vs N, 12 tasks x 3 seeds, cost $10.22): G1 FAILED.
- P1 success: +13.9 pts, CI (-5.6, +36.1), McNemar b=1 c=3, p=0.625.
- P2 non-cache tokens: -1.7%, CI (-3.6%, +0.4%).
- Cost: -5.3%, CI (-7.8%, -2.6%).
- Harm: 1 task (decision-2).

Decision: stage B and phase 2 are cancelled. No memory skill. For large repos or project memory, users may consider an external code-graph or memory tool as an optional companion (README only, no tool name in skills).
