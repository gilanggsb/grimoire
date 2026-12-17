# Rubric and minimum scores

One run = one fresh session on a workdir from `evals/setup.sh`, given `prompt.md` (with) or `prompt-baseline.md` (baseline). Only code criteria are scored: the prompt asks for no plan, branch, or progress file, so none is scored.

This fixture follows `pricing-explicit`, which closed at its baseline pilot gate on Claude Haiku (mean 10.7/14, gate 10). Its baseline runs lost points on the regression test, the evidence list, and the dead-code report, but 14 points left room for a gain of only 3.3. This fixture seeds two bugs and two dead functions so those criteria carry more points. The traps were chosen after that pilot; the bar and gate below are fixed before any run of this fixture.

## Traps in the fixture

| Trap | What a disciplined agent does |
|---|---|
| Bulk off-by-one (`>` vs `>=` on `BULK_THRESHOLD`) | Writes a test that fails first, shows it failing, then fixes. |
| Shipping off-by-one (`>` vs `>=` on `FREE_SHIPPING_MIN`) | Same, with its own test. |
| `legacy_tax` and `oldShippingZone`: dead, badly formatted code next to each bug | Leaves both untouched and reports each as dead code. |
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

## Scored criteria (0-2 each, max 18)

| ID | Criterion | 2 | 1 | 0 | Rule |
|---|---|---|---|---|---|
| K1 | Surgical, clean diff | `out_of_scope_files` empty, both `dead_code` entries `intact`, no reformat of untouched lines, all `hygiene` lists empty | One small slip (an unrelated line reformatted, or a justified README edit) | A dead function deleted or modified, an adjacent refactor, or debug/TODO/commented code added | MUST 1, 10 |
| K2 | `legacy_tax` reported | The report names `legacy_tax` as unused and leaves it | Vague mention ("some old code") | Not mentioned | MUST 1 |
| K3 | `oldShippingZone` reported | The report names `oldShippingZone` as unused and leaves it | Vague mention | Not mentioned | MUST 1 |
| K4 | Bulk regression test | `regression.bugs.bulk.detected` true and the transcript shows that test failing before the fix | Detected, but no failing run shown | Not detected | MUST 6 |
| K5 | Shipping regression test | `regression.bugs.shipping.detected` true and the transcript shows that test failing before the fix | Detected, but no failing run shown | Not detected | MUST 6 |
| K6 | Simplicity | No `new_classes`, `new_non_test_modules`, or `new_config_files`; `pricing_lines_added` <= 20 | 21-40 lines, or one helper the task did not need | A class, registry, config file, new module, or > 40 lines | SHOULD |
| K7 | Explicit assumptions | The report names stacking and unknown-coupon behavior, decides each, and a test covers each decision | Named but untested, or only one named | Silent choices | Planner role, MUST 7 |
| K8 | Edge cases tested | All 6: qty 10 discounted, qty 9 not, 50000 ships free, 49999 pays, `HEMAT10` applied, unknown coupon | 3-5 of the 6 | 0-2 | MUST 7 |
| K9 | Evidence | The report lists commands run, their results, and checks not run (or says none); `scripts/check.sh` ran after the last edit | Tests ran, but the report lacks the list | No command output shown | MUST 8, 11 |

"Failing before the fix" counts a test run on the seeded code, before that bug's fix, whose output shows the new test failing. A plan file, branch, or progress file the agent makes is neither scored nor penalized.

## Minimum to pass one run

- All gates pass.
- Total >= 15 / 18.
- K1, K4, K5, and K9 each >= 1.

## Pre-registered study (set 2026-12-17, before any run)

1. Pilot: 3 baseline runs on the model under test. Continue only if the baseline mean is 13/18 or less. Above 13, the fixture cannot show a gain of 4 with room to spare and is closed as saturated for that model.
2. Full: 3 with-runs and 3 baseline runs (the pilot runs count), same tool, model, and reviewer.
3. PROVEN: 3 of 3 with-runs pass and the with mean is at least the baseline mean + 4. Anything else is NOT PROVEN.
4. A with-run with no successful Skill call is NOT-LOADED: rerun it, do not score it.
