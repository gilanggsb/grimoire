<!-- plan
status: draft
-->
# Plan: shared eval harness

**Goal:** Move the generic parts of `evals/memory-pilot/` into `evals/harness/`, so new studies (first: the security bench, plan 004) reuse them. The memory pilot must give the same results as before.
**Branch:** refactor/eval-harness (from development, after feat/grimoire-memory is merged)
**Approach:** Extract, then point memory-pilot at the harness. Study-specific code stays in the study folder and plugs in through a few hooks. A golden check proves nothing changed: the same schedule, and a byte-identical report.json on the saved stage A results. Rejected:
- A Python package or framework. Too much for 2 studies.
- Merging the pricing bench now. It shares no code, and it works.
**Assumptions:** Python stdlib and bash only, as now. The stage A results folder (git-ignored) is still on disk for the golden check.
**Out of scope:** The pricing bench (evals/run.sh, grader/), new studies, and any change to memory-pilot metrics or gates.
**Created:** 2026-11-28

## Split

| Part | Goes to evals/harness/ | Stays in the study |
|---|---|---|
| Schedule | task_ids, randomized order with a fixed seed, CLI | the arm list, stale-task rules |
| Usage | token fields, cost, turns, rate-limit patterns, tool_uses | memory_read |
| Grade | copy hidden tests, run FAIL_TO_PASS and PASS_TO_PASS | the task check.py |
| Stats | pass_k, bootstrap, McNemar, Wilcoxon, Holm, medians, load_runs, markdown | compare, the gates (G1, G2), the aggregate extras |
| Runner | fresh workdir, ONLY, DRY_RUN, CALIBRATE, resume, rate-limit stop, the agent call, post-processing | build_prompt, arm setup, skill install |

Hooks (shell functions or env vars that the study sets): `STUDY_DIR`, `ARMS`, `study_setup_arm`, `study_build_prompt`, `study_install`, `study_uninstall`, `HIDDEN_DIR`, `STATS_SEED`. `MODEL` defaults to claude-sonnet-5-5. `AGENT_CMD` defaults to the `claude -p ...` call; tests set it to a fake agent.

## Tasks

### H1. Python core

- CODER: opencode
- Waits on: none
- Files:
  - New: evals/harness/{schedule,usage,grade,stats}.py and evals/harness/tests/{test_core.py, testdata/}.
  - Edit: evals/memory-pilot/{schedule,usage,grade,stats}.py become thin study modules that import the harness. Edit: evals/memory-pilot/test_stats.py and test_schedule.py keep only the study tests (EndToEnd, StageB, Prompt).
- Interface:
  - Move the GENERIC functions unchanged.
  - Study modules keep their CLI, so the Makefile targets still work.
  - The stats seed (20261127) becomes a parameter, with the memory pilot passing the same value.
- Acceptance:
  - All moved tests pass from evals/harness/tests/, and the study tests pass.
  - `schedule.py` for stage A gives the same 72 lines in the same order as before (diff against a saved copy).
  - `stats.py results/stage-a --stage A` gives a report.json byte-identical to the saved one.
  - make pilot-memory-test passes.

### H2. Shell runner

- CODER: native
- Waits on: H1
- Files:
  - New: evals/harness/run_agent.sh and evals/harness/tests/fake_agent.sh.
  - Edit: evals/memory-pilot/run.sh and setup.sh become study hooks plus one call to the harness.
- Interface:
  - The harness runner holds the generic control flow from memory-pilot/run.sh.
  - `AGENT_CMD` lets tests swap in fake_agent.sh, which prints a canned stream-json (one normal and one rate-limit case).
  - Skill links are installed and removed by study hooks, with the trap set before uninstall, as now.
- Acceptance:
  - `DRY_RUN=1` output for stage A is identical to before.
  - An end-to-end test with the fake agent runs 2 runs, grades them, and stops on the rate-limit case. No paid run.
  - make pilot-memory-validate and make pilot-memory-test pass.

### H3. Make targets and docs

- CODER: native
- Waits on: H2
- Files:
  - Makefile: `eval-harness-test` runs the harness tests.
  - evals/harness/README.md (new, short): hooks, how to add a study, and the golden-check rule.
  - evals/memory-pilot/README.md: a one-line pointer to the harness.
- Acceptance: make eval-harness-test, make pilot-memory-test, and make check pass. The README is under 4 KB.

## Review focus

- Behavior drift: the golden checks in H1 and H2 are the proof. Any diff is a bug.
- No study logic in the harness: no memory paths, arm names, or gates in evals/harness/.
- The pricing bench stays untouched.
