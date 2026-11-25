# Grimoire benchmark

Tests whether Grimoire changes agent behavior on one realistic task. It checks the claims the main README makes: surgical edits, tests that prove fixes, evidence over assertions, simple code, and a bounded progress log.

| File | Purpose |
|---|---|
| `prompt.md` | The one prompt given to the agent. It does not name Grimoire. |
| `fixture/` | Small pricing project with an off-by-one bug and traps. |
| `setup.sh` | Copies the fixture into a fresh git workdir tagged `bench-base`. |
| `grader/grade.py` | Objective checks: hidden tests, regression-test detection, diff scope, simplicity, hygiene, progress log. Python 3 standard library only. |
| `grader/` (other files) | Hidden tests and a reference solution. Never give these to the agent. |
| `rubric.md` | Gates, criteria, and minimum scores. |
| `reviewer-prompt.md` | Prompt for a separate agent that scores the run. |

## Run once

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

## Limits

- One task in one language. It shows the skill helps on this kind of task, not on every task.
- The reviewer knows the condition because G1 reads the transcript. Keep scoring tied to the anchors and quoted evidence.
- `regression.detected` only counts tests that import `pricing` directly. Tests that import a new module the agent added fail on both versions and are not counted.
