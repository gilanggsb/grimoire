# Grimoire benchmark

Tests whether Grimoire changes agent behavior on realistic tasks. It checks the claims the main README makes: surgical edits, tests that prove fixes, evidence over assertions, simple code, and a bounded progress log.

| File | Purpose |
|---|---|
| `fixtures/<name>/` | One benchmark fixture: agent workdir, prompt, rubric, and objective grader. |
| `setup.sh` | Copies the selected fixture into a fresh git workdir tagged `bench-base`. |
| `grader/grade.py` | Shared checks: diff scope, hygiene, progress/plan files, branch state, and JSON output. Python 3 standard library only. |
| `reviewer-prompt.md` | Generic prompt for a separate agent that applies the selected fixture's rubric. |
| `run.sh`, `review.sh`, `grader/summary.py` | Automation behind the `make bench*` targets in the root `Makefile`. |

## Fixture layout

Each fixture lives at `fixtures/<name>/` and contains:

- `workdir/`: files copied into the isolated agent workdir.
- `prompt.md`: prompt given to the agent.
- `prompt-phase2.md` (optional): makes the fixture two-phase. The runner starts a fresh, separate agent invocation in the same workdir with this prompt after phase 1. It saves `run-phase1.diff`, then grades and writes `run.diff` from the final state.
- `rubric.md`: fixture-specific gates, criteria, and minimum scores.
- `grader.py`: Python module exposing `grade(workdir, shared)`; it returns the fixture-specific portion of `grade.json`. It may also expose `summary(report)` for stderr output.
- `reviewer-notes.md` (optional): extra fixture-specific guidance supplied to the reviewer.

Fixture graders use helpers from `grader/grade.py`; shared diff scope, hygiene, progress/plan reading, branch reporting, and JSON serialization stay there. Hidden tests and reference implementations belong beside the fixture grader, outside `workdir/`, so the agent cannot see them.

`FIXTURE` selects the fixture and defaults to `pricing`. The scripts also accept it as an argument: `setup.sh <dest> <fixture>`, `run.sh <tool> <mode> <runs> <fixture>`, `review.sh <fixture>`, and `summary.py <fixture>`.

## Quick run (Makefile)

From the repo root:

```sh
make bench                                      # pricing: 3 with, 3 baseline, review, summary
make bench FIXTURE=pricing TOOL=codex RUNS=1    # select fixture, tool, and run count
make bench TOOL=agy RUNS=1                      # Antigravity (agy CLI)
make bench-with                                 # or one step at a time:
make bench-baseline                             #   bench-with, bench-baseline,
make bench-review                               #   bench-review, bench-summary
make bench-summary
make bench-clean                                # delete results and recorded workdirs
```

- Results go to `evals/results/<stamp>-<fixture>-<tool>-<mode>-<n>/` (git-ignored): transcript, grade.json, diff, review.md. Two-phase fixtures also produce `transcript-phase2.jsonl`, `agent-phase2.stderr`, and `run-phase1.diff`; the unsuffixed transcript and stderr are phase 1.
- `bench-with` links this clone's skill. `bench-baseline` unlinks it and links it back afterwards. If Grimoire is also installed from somewhere else, the run stops instead of producing a wrong baseline.
- Override commands when your CLI flags differ: `AGENT_CMD="claude -p --model sonnet" make bench-with`, `REVIEW_CMD="..." make bench-review`. The prompt is appended as the last argument. Claude runs use `BENCH_MODEL` (default `sonnet`). Antigravity runs use `AGY_MODEL` (default: agy's default).
- OpenCode runs use a temp config dir, not your own config. It keeps only the `provider` (opencode v1) or `providers` (v2) block, plus `$schema`, from `~/.config/opencode/opencode.jsonc` (or `opencode.json`), so custom providers work. Set `OPENCODE_BENCH_PROVIDERS_FROM=<path>` to read another file. `{env:NAME}` placeholders are not resolved: set provider env vars in the environment. If there is no config or no provider key, nothing is written.
- `REVIEW_TOOL` selects the reviewer (`claude` by default; `opencode` is also supported), and optional `REVIEW_MODEL` selects its model; `REVIEW_CMD` still overrides both. OpenCode reviews use a temporary working directory and a provider-only temporary config so installed skills cannot bias the score.

## Run once by hand

```sh
wd=$(FIXTURE=pricing evals/setup.sh)                    # 1. fresh workdir
# 2. open a NEW agent session with $wd as its working directory,
#    paste evals/fixtures/pricing/prompt.md, let it finish, save the transcript
python3 evals/grader/grade.py "$wd" pricing > grade.json # 3. objective checks
git -C "$wd" diff bench-base > run.diff
# 4. give reviewer-prompt.md, the fixture rubric, grade.json, run.diff, and the
#    transcript to a separate agent; it returns the score table
```

Run the agent from inside `$wd` only. If it can see this repo, it can read the hidden tests.

## Prove it is useful

Do 3 runs with Grimoire installed and 3 baseline runs after `./install.sh --uninstall`, with the same fixture, tool, and model. The pass bar is in that fixture's `rubric.md`. Repeat in each tool you claim to support.

## Pricing fixture checks

The pricing prompt asks the agent to save a plan file and work on its own branch.

- K8 scores the saved plan: file name, Created and Updated times, edge cases, and Branch.
- K10 scores the branch. It must exist before the first edit.
- `grade.json` has a `branch` object: `current`, `base`, `differs_from_base`, `commits_since_base`, `plan_branch`, `matches_plan`.
- `task_log.plan_files` lists each plan file with flags: `name_ok`, `has_created`, `has_updated`, `has_edge_cases`, `has_branch`, `branch`.
- Max score is 20. Pass is 17/20.
- Old results (scored /18, no plan file) are not comparable. Rerun the bench.

## Limits

- The pricing fixture is one task in one language. It shows the skill helps on this kind of task, not on every task.
- The reviewer knows the condition because G1 reads the transcript. Keep scoring tied to the anchors and quoted evidence.
- Pricing's `regression.detected` only counts tests that import `pricing` directly. Tests that import a new module the agent added fail on both versions and are not counted.

## With-only fixtures

A fixture containing a `with-only` marker is a correctness check for behavior supplied by Grimoire itself, so `run.sh` skips `baseline` mode. Its summary reports the absolute pass rate and mean score for reviewed `with` runs instead of a with-versus-baseline gain. The `init` fixture uses this mode.
