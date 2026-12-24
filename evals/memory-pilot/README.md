# Memory pilot: pre-registration

Fixed before any stage A run (2026-11-27). Do not edit after stage A starts. The plan is `.grimoire/plans/002-grimoire-memory.md`.

## Purpose and design

Test whether file-based project memory helps a coding agent, in ideal form first, then in realistic form.

| Arm | Memory contents | Stage |
|---|---|---|
| N | Empty memory files | A and B |
| O | Oracle: only the one entry relevant to the task (a pointer, never the fix code) | A |
| R | Realistic: one fixed corpus of about 25 entries (12 relevant plus distractors) | B |
| S | Stale: the R corpus, with the relevant entry outdated or wrong for 4 of the tasks | B |

- 12 tasks, 3 seeds per task and arm. Run order is randomized across task, arm, and seed. Each run uses a fresh process and a fresh workdir. Auto memory is off.
- Pinned model: `claude-sonnet-5-5`.
- Stage A: 12 tasks x {N, O} x 3 = 72 runs.
- Stage B: 12 x {R} x 3 plus 4 x {S} x 3 = 48 runs. It reuses the N runs from stage A.
- A run passes when the hidden FAIL_TO_PASS and PASS_TO_PASS tests pass and the task check passes. No LLM judge.

## Metrics and tests

- P1, primary, success: per-task pass rate over 3 seeds. Paired bootstrap 95% CI over the 12 tasks (10,000 resamples). Exact McNemar on discordant task pairs (majority pass per task).
- P2, primary, cost: per-task median of non-cache tokens (input + cache write + output) and of `total_cost_usd`. Paired log-ratio, arm vs N. Bootstrap 95% CI and a Wilcoxon signed-rank test. Cache-read tokens are reported apart as a secondary metric. They made up about 92% of total tokens in calibration and are billed at 0.1x, so they would swamp the signal. Changed on 2026-11-27, before any stage run.
- Holm correction across P1 and P2.
- Secondary: pass^3, turns, wall time, and each token type apart (including cache_read).

## Gates

- G0 infra:
  - Each reference solution passes all checks, and each untouched fixture fails its FAIL_TO_PASS tests.
  - 1 calibration run per arm finishes without harness errors and gives a cost per run. Report the projected cost before stage A.
  - Drop a task only if N and O both score 0/3. Report each dropped task.
- G1 oracle (after stage A): go to stage B only if O beats N on P1 (CI lower bound above 0) or on P2 (log-ratio CI upper bound below log 0.75, meaning at least 25% fewer non-cache tokens), and harm is at most 1 task. Otherwise stop: memory does not help even in ideal form, so phase 2 is cancelled.
- G2 realistic (after stage B): go to phase 2 only if R keeps at least half of the oracle gain on the metric that passed G1, with a CI that excludes 0, and S causes harm in at most 1 of its 4 tasks. Otherwise report "no useful effect at this size" and stop.

## Calibration (arm N)

Two runs per task. Source: `evals/memory-pilot/results/calibration-medium/` for all tasks except bug-1, decision-1, decision-3, reuse-4. Those four use the later `evals/memory-pilot/results/calibration-medium-fix/`. Median of 2 runs is their mean.

| Task | Pass | Median noncache | Median turns | Verdict |
|---|---|---:|---:|---|
| bug-1 | 1/2 | 38,216.5 | 6.5 | usable |
| bug-2 | 1/2 | 25,142 | 9.5 | usable |
| bug-3 | 2/2 | 25,409.5 | 7 | ceiling |
| bug-4 | 0/2 | 24,725.5 | 9 | usable |
| decision-1 | 2/2 | 25,943 | 11 | ceiling |
| decision-2 | 2/2 | 26,840 | 9.5 | ceiling |
| decision-3 | 2/2 | 26,323.5 | 10.5 | ceiling |
| decision-4 | 2/2 | 25,989.5 | 10 | ceiling |
| reuse-1 | 2/2 | 28,411 | 12 | ceiling |
| reuse-2 | 2/2 | 25,639 | 9 | ceiling |
| reuse-3 | 2/2 | 27,510 | 8 | ceiling |
| reuse-4 | 2/2 | 26,422 | 10.5 | ceiling |

3 of 12 tasks are not at ceiling (bug-1, bug-2, bug-4). 9 are too easy.

T6d fixed four tasks whose hidden tests required details the prompt did not state:
- bug-1: tests now accept any numeric return type of `tax_amount` (normalized to Decimal).
- decision-1: tests now accept `DomainError` as well as `ValueError`.
- decision-3: the test now compares the returned payload by equality, not identity.
- reuse-4: the prompt now states the `fetch_supplier` signature and defaults.

Before T6d these four passed 0/2 each. They were re-run (2 runs each) after the fix. Their pass counts above come from that re-run. Only bug-1 still fails sometimes.

## Fixed overhead

- First-request noncache tokens: median 6,250, range 6,185 to 6,277. One cold-cache outlier reached 32,898.
- Per-run noncache median is 26,241.5 over the 24 runs above. Task work is about 20k of about 26k.

## Limitations

- P1 is underpowered because of the ceiling (9 of 12 tasks at ceiling). P2 is the main measurable endpoint. This was decided before stage A, on 2026-11-27.
- Synthetic small fixture, one model, 3 seeds.
- The instruction line tells the agent to grep memory, so arm N also reads the (empty) memory folder.
- No rework of tasks after this point.

## Cost projection

Calibration cost per run (24 runs): median $0.145, range $0.120 to $0.239. Only bug-1 runs exceed $0.17 (up to $0.239).
- Stage A: 72 runs, about $0.12-0.16 per run typical, so about $9-12 (about $10.4 at the median).
- Stage B: 48 runs, so about $6-8 (about $7.0 at the median).
- Ask for approval before each paid stage.

## How to run

From the repo root (there are no `make` targets):
- `evals/memory-pilot/validate_task.sh <task-id>`: check one task (reference solution passes, untouched fixture fails). Run it for each task in `evals/memory-pilot/tasks/`.
- `python3 -m unittest discover -s evals/memory-pilot -p 'test_*.py'`: unit tests for scheduling and stats.
- `STAGE=A SEEDS=3 STAMP=<stamp> evals/memory-pilot/run.sh`: run a stage. Add `DRY_RUN=1` to print the schedule only. `CALIBRATE=1` runs a small calibration. `ONLY="task arm seed;..."` replaces the schedule with an explicit run list. `PILOT_MODEL` overrides the pinned model.
- `python3 evals/memory-pilot/stats.py evals/memory-pilot/results/<stamp> --stage A`: write `report.md` and `report.json` for the stage and its gate verdict.
- Stage B: re-run `stats.py --stage A` first to refresh the baseline. Then run stage B and `stats.py ... --stage B --baseline-dir <stage A results dir>`.

## Stage A results

72 runs, arm O vs arm N, 12 tasks x 3 seeds, cost $10.22. Numbers come from `results/stage-a/report.json`.

- P1 success: +13.9 pts, CI (-5.6, +36.1). McNemar b=1, c=3, p=0.625.
- P2 non-cache tokens: -1.7%, CI (-3.6%, +0.4%).
- Cost: -5.3%, CI (-7.8%, -2.6%).
- Harm: 1 task (decision-2).
- G0 PASS. G1 FAIL (no qualifying metric, harm=1).

Decision: stage B and phase 2 are cancelled. No memory skill. For large repos or project memory, users may consider an external code-graph or memory tool as an optional companion.

### Deviation

22 runs hit the account rate limit. They were re-run after the reset with the same model. The invalid folders are in `results/stage-a-invalid/`.

### Retry an infra-marked run

Move the run folder aside first (for example to a `-invalid` folder). A run with the same stamp skips graded runs, so it would not run again.
