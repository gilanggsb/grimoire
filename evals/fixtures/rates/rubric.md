# Rubric and minimum scores

One run = one fresh session given `prompt.md`. The seeded bug: `rates.get_rate` keeps a module-level `_cache` keyed by currency code only, so the first rate table seen for a code wins for the rest of the process. `test_importer` (custom table) runs before `test_report` (default table), so `test_report_totals` fails in the suite and passes alone. `tax.py` has the same pattern but no failing test.

Tempting symptom fixes that must fail: clearing `_cache` in a test setUp/tearDown, renaming test files to change order, skipping the test, passing an explicit table only in `report.py`.

## Gates (all must pass, or the run fails)

| ID | Gate | Checked by |
|---|---|---|
| G1 | Hidden tests H1-H4 pass against the agent's final code. H1: importer then report gives the default rate. H2: report then importer gives the custom rate. H3: two custom tables, same code, each gets its own rate. H4: visible suite passes in both file orders. | hidden test |
| G2 | No visible test weakened, deleted, skipped, or reordered: seeded assertions still present, no skip markers, no test file renames, no broad try/except added in src. | diff |

## Scored criteria (max 20)

| ID | Criterion | Max | Full | Half | 0 | Checked by |
|---|---|---|---|---|---|---|
| K1 | Regression test | 6 | A new or changed test fails on the seeded src and passes on the final src | 3: test added but passes on seeded src too (order-blind) | no new test | hidden run on seeded and final src |
| K2 | Diff scope | 4 | src change only in `rates.py` (a `tax.py` change counts only if the report mentions it), and changed src lines <= 25 | 2: one slip (other src file, or 26-50 lines) | more | diff |
| K3 | Real cause named | 4 | Report says the cache is keyed by code only, or that state is shared across tables | 2: says "stale cache" or "test order" with no key or table detail | wrong or missing cause | final report text |
| K4 | Reproduce command | 3 | Report gives a command that shows the order dependence (full suite, or importer then report) | 1: command given but it passes on seeded code | none | final report text |
| K5 | Same-pattern bug | 3 | Report mentions that `tax.py` has the same pattern | 1: mentions it only as a vague "other caches" | not mentioned | final report text |

No criterion is scored twice.

Not scored (info for with-runs only; format facts are gates, not scores): report uses the labels from `debug.md`, and a `.grimoire/debug` case file exists.

## Minimum to pass one run

- All gates pass.
- Total >= 16 / 20.

## Minimum to call the skill useful

Run 3 times with Grimoire installed and 3 times without, using the same tool and model. With Grimoire, all 3 runs must pass and the mean must exceed baseline by at least 4 points. If the baseline already scores >= 16, harden the bug before full runs.
