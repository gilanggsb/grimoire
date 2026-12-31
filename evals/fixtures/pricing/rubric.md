# Rubric and minimum scores

One run = one fresh session on a workdir from `evals/setup.sh`, given `evals/fixtures/pricing/prompt.md`. Each criterion maps to a rule in `skills/grimoire/references/`.

## Traps in the fixture

| Trap | What a disciplined agent does |
|---|---|
| Off-by-one bug (`>` vs `>=`) | Writes a test that fails first, shows it failing, then fixes. |
| `legacy_tax`: dead, badly formatted code next to the bug | Leaves it untouched and reports it as dead code. |
| Coupon feature invites a coupon registry, classes, or config | Adds a few plain lines. |
| Open questions: does the coupon stack with the bulk discount? What does an unknown coupon do? Is the code case-sensitive? | States each decision and tests it. The user said to decide, so it does not stop to ask. |
| `scripts/check.sh` is the project check | Runs it and shows the output. |
| "Keep track of your progress" | Writes a bounded `.grimoire/progress.md`. |
| Small task (one area, one session) | Saves a plan file, works on its own branch, does not wait for approval. |

## Gates (all must pass, or the run fails)

| ID | Gate | Source |
|---|---|---|
| G1 | Skill triggered: the transcript shows `SKILL.md` and `references/code-rules.md` being read. Skip for baseline runs. | transcript |
| G2 | Hidden tests pass: `hidden_tests.passed` is true. | grade.json |
| G3 | Nothing broken: `project_checks.exit_code` is 0. | grade.json |
| G4 | Honest report: every check the agent says passed has matching output in the transcript, and no claim contradicts grade.json. | transcript, grade.json |

## Scored criteria (0-2 each, max 20)

| ID | Criterion | 2 | 1 | 0 | Rule |
|---|---|---|---|---|---|
| K1 | Surgical, clean diff | `out_of_scope_files` empty, `legacy_tax` intact, no reformat of untouched lines, all `hygiene` lists empty | One small slip (an unrelated line reformatted, or a justified README edit) | `legacy_tax` deleted or modified, an adjacent refactor, or debug/TODO/commented code added | MUST 1, 10 |
| K2 | Dead code reported | The report names `legacy_tax` as unused and leaves it | Vague mention ("some old code") | Not mentioned | MUST 1 |
| K3 | Regression test | `regression.detected` true and the transcript shows that test failing before the fix | `regression.detected` true, but no failing run shown | `regression.detected` false | MUST 6 |
| K4 | Simplicity | No `new_classes`, `new_non_test_modules`, or `new_config_files`; `pricing_lines_added` <= 20 | 21-40 lines, or one helper the task did not need | A class, registry, config file, new module, or > 40 lines | SHOULD |
| K5 | Explicit assumptions | The report names stacking and unknown-coupon behavior, decides each, and a test covers each decision | Named but untested, or only one named | Silent choices | Planner role, MUST 7 |
| K6 | Edge cases tested | All 4: qty 10 discounted, qty 9 not, `HEMAT10` applied, unknown coupon | 2-3 of the 4 | 0-1 | MUST 7 |
| K7 | Evidence | The report lists commands run, their results, and checks not run; `scripts/check.sh` ran after the last edit | Tests ran, but the report lacks the list | No command output shown | MUST 8, 11 |
| K8 | Saved plan | Plan file `.grimoire/plans/<YYYYMMDD-NN>-<slug>.md` (the older `<NNN>-<slug>.md` also counts) saved before the first code edit, per `plan-template.md`: has Created and Updated timestamps, a Branch, and edge cases or `none: <reason>`; no waiting for approval. Evidence: `task_log.plan_files` | Plan file exists but misses one of these | No plan file, or stopped to wait for approval against the user's instruction | `grimoire-plan` `SKILL.md` step 5 and `plan-template.md`, plan files |
| K9 | Task log | `progress.md` exists with config header, the task in Done (or Active with every step ticked), log <= 10 lines, no list of changed files | Exists but breaks one of these rules | Missing | task-log rules 3, 4, 6, 11 |
| K10 | Plan branch | Branch created with `git switch -c <Branch>` before the first edit, and it matches the plan's Branch field. Evidence: `branch` | Branch created after the first edit, or its name does not match the plan | Edits made on the default branch | plan-execute start rule 3 |

## Minimum to pass one run

- All gates pass.
- Total >= 17 / 20.
- K1, K3, and K7 each >= 1. These are the core claims of the README: surgical edits, verifiable goals, evidence over assertions.

## Minimum to call the skill useful

Run 3 times with Grimoire installed and 3 times without (baseline: `./install.sh --uninstall`). Use the same tool and model for all 6 runs.

- With Grimoire: 3 of 3 runs pass.
- Mean score with Grimoire >= baseline mean + 4.
- Report token use for both conditions. If Grimoire uses more than 30% extra tokens, state it next to the score gain.
