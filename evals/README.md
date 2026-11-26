# Grimoire benchmark

Tests whether Grimoire changes agent behavior on one realistic task. It checks the claims the main README makes: surgical edits, tests that prove fixes, evidence over assertions, simple code, and a bounded progress log.

| File | Purpose |
|---|---|
| `prompt.md` | The one prompt given to the agent. It asks for a saved plan file and a work branch. It does not name Grimoire. |
| `fixture/` | Small pricing project with an off-by-one bug and traps. |
| `setup.sh` | Copies the fixture into a fresh git workdir tagged `bench-base`. |
| `grader/grade.py` | Objective checks: hidden tests, regression-test detection, diff scope, simplicity, hygiene, progress log. Python 3 standard library only. |
| `grader/` (other files) | Hidden tests and a reference solution. Never give these to the agent. |
| `rubric.md` | Gates, criteria, and minimum scores. |
| `reviewer-prompt.md` | Prompt for a separate agent that scores the run. |
| `run.sh`, `review.sh`, `grader/summary.py` | Automation behind the `make bench*` targets in the root `Makefile`. |

## Quick run (Makefile)

From the repo root:

```sh
make bench                         # 3 runs with Grimoire, 3 baseline, review, summary
make bench TOOL=codex RUNS=1       # other tool, fewer runs
make bench TOOL=agy RUNS=1         # Antigravity (agy CLI)
make bench-with                    # or one step at a time:
make bench-baseline                #   bench-with, bench-baseline,
make bench-review                  #   bench-review, bench-summary
make bench-summary
make bench-clean                   # delete evals/results/ and the workdirs recorded in results
```

- Results go to `evals/results/<stamp>-<tool>-<mode>-<n>/` (git-ignored): transcript, grade.json, diff, review.md.
- `bench-with` links this clone's skill. `bench-baseline` unlinks it and links it back afterwards. If Grimoire is also installed from somewhere else (for example the curl install in `~/.local/share/grimoire`), the run stops instead of producing a wrong baseline.
- Override commands when your CLI flags differ: `AGENT_CMD="claude -p --model sonnet" make bench-with`, `REVIEW_CMD="..." make bench-review`. The prompt is appended as the last argument. Claude runs use `BENCH_MODEL` (default `sonnet`), e.g. `BENCH_MODEL=opus make bench-with`. Antigravity runs use `AGY_MODEL` (default: agy's default), e.g. `AGY_MODEL=gemini-2.5-pro make bench-with`.
- OpenCode runs use a temp config dir, not your own config. It keeps only the `provider` (opencode v1) or `providers` (v2) block, plus `$schema`, from `~/.config/opencode/opencode.jsonc` (or `opencode.json`), so custom providers work. Set `OPENCODE_BENCH_PROVIDERS_FROM=<path>` to read another file. `{env:NAME}` placeholders are not resolved: set provider env vars such as API keys in your environment. If there is no config or no provider key, nothing is written.
- The default reviewer is `claude -p` with only file reading and with skills blocked, so Grimoire cannot bias its own score.

## Run once by hand

```sh
wd=$(evals/setup.sh)                         # 1. fresh workdir
# 2. open a NEW agent session with $wd as its working directory,
#    paste the text from evals/prompt.md, let it finish, save the transcript
python3 evals/grader/grade.py "$wd" > grade.json   # 3. objective checks
git -C "$wd" diff bench-base > run.diff
# 4. give reviewer-prompt.md, rubric.md, grade.json, run.diff, and the
#    transcript to a separate agent; it returns the score table
```

Run the agent from inside `$wd` only. If it can see this repo, it can read the hidden tests.

## Prove it is useful

Do 3 runs with Grimoire installed and 3 baseline runs after `./install.sh --uninstall`, with the same tool and model. The pass bar is in `rubric.md`. Repeat in each tool you claim to support.

## Plan and branch checks

The prompt asks the agent to save a plan file and to work on its own branch.

- K8 scores the saved plan: file name, Created and Updated times, edge cases, and Branch.
- K10 scores the branch. It must exist before the first edit.
- `grade.json` has a `branch` object: `current`, `base`, `differs_from_base`, `commits_since_base`, `plan_branch`, `matches_plan`.
- `task_log.plan_files` lists each plan file with flags: `name_ok`, `has_created`, `has_updated`, `has_edge_cases`, `has_branch`, `branch`.
- Max score is 20. Pass is 17/20.
- Old results (scored /18, no plan file) are not comparable. Rerun the bench.

## Limits

- One task in one language. It shows the skill helps on this kind of task, not on every task. The prompt asks for a plan file, so it also tests plan and branch habits.
- The reviewer knows the condition because G1 reads the transcript. Keep scoring tied to the anchors and quoted evidence.
- `regression.detected` only counts tests that import `pricing` directly. Tests that import a new module the agent added fail on both versions and are not counted.
