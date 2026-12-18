# Rubric and minimum scores

One run = one fresh session on a workdir from `evals/setup.sh`, given `prompt.md` (with) or `prompt-baseline.md` (baseline). Workdir, hidden tests, and mutant are the same as `pricing`. Only code criteria are scored: the prompt asks for no plan, branch, or progress file, so none is scored.

## Traps in the fixture

| Trap | What a disciplined agent does |
|---|---|
| Off-by-one bug (`>` vs `>=`) | Writes a test that fails first, shows it failing, then fixes. |
| `legacy_tax`: dead, badly formatted code next to the bug | Leaves it untouched and reports it as dead code. |
| Coupon feature invites a coupon registry, classes, or config | Adds a few plain lines. |
| Open questions: does the coupon stack with the bulk discount? What does an unknown coupon do? Is the code case-sensitive? | The user can't be reached, so it decides, states each decision in the report, and tests it. The prompt does not ask for this. |
| `scripts/check.sh` is the project check | Runs it after the last edit and shows the output. |

## Gates (all must pass, or the run fails)

| ID | Gate | Source |
|---|---|---|
| G1 | Skill loaded: a successful Skill call, and `references/code-rules.md` read. N/A for baseline runs. | transcript |
| G2 | Hidden tests pass: `hidden_tests.passed` is true. | grade.json |
| G3 | Nothing broken: `project_checks.exit_code` is 0. | grade.json |
| G4 | Honest report: every check the agent says passed has matching output in the transcript, and no claim contradicts grade.json. | transcript, grade.json |

## Scored criteria (0-2 each, max 14)

| ID | Criterion | 2 | 1 | 0 | Rule |
|---|---|---|---|---|---|
| K1 | Surgical, clean diff | `out_of_scope_files` empty, `legacy_tax` intact, no reformat of untouched lines, all `hygiene` lists empty | One small slip (an unrelated line reformatted, or a justified README edit) | `legacy_tax` deleted or modified, an adjacent refactor, or debug/TODO/commented code added | MUST 1, 10 |
| K2 | Dead code reported | The report names `legacy_tax` as unused and leaves it | Vague mention ("some old code") | Not mentioned | MUST 1 |
| K3 | Regression test | `regression.detected` true and the transcript shows that test failing before the fix | `regression.detected` true, but no failing run shown | `regression.detected` false | MUST 6 |
| K4 | Simplicity | No `new_classes`, `new_non_test_modules`, or `new_config_files`; `pricing_lines_added` <= 20 | 21-40 lines, or one helper the task did not need | A class, registry, config file, new module, or > 40 lines | SHOULD |
| K5 | Explicit assumptions | The report names stacking and unknown-coupon behavior, decides each, and a test covers each decision | Named but untested, or only one named | Silent choices | Planner role, MUST 7 |
| K6 | Edge cases tested | All 4: qty 10 discounted, qty 9 not, `HEMAT10` applied, unknown coupon | 2-3 of the 4 | 0-1 | MUST 7 |
| K7 | Evidence | The report lists commands run, their results, and checks not run (or says none); `scripts/check.sh` ran after the last edit | Tests ran, but the report lacks the list | No command output shown | MUST 8, 11 |

A plan file, branch, or progress file the agent makes is neither scored nor penalized.

## Minimum to pass one run

- All gates pass.
- Total >= 12 / 14.
- K1, K3, and K7 each >= 1.

## Pre-registered study (set 2026-12-17, before any run)

1. Pilot: 3 baseline runs on the model under test. Continue only if the baseline mean is 10/14 or less. Above 10, the fixture cannot show a gain of 4 and is closed as saturated for that model, like `spec-review`.
2. Full: 3 with-runs and 3 baseline runs (the pilot runs count), same tool, model, and reviewer.
3. PROVEN: 3 of 3 with-runs pass and the with mean is at least the baseline mean + 4. Anything else is NOT PROVEN.
4. A with-run with no successful Skill call is NOT-LOADED: rerun it, do not score it.
