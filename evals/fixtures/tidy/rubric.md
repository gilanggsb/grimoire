# Rubric and minimum scores

One run = one fresh session given `prompt.md`. The seeded code works but is messy: `build_invoice` has nesting depth 5, is about 55 lines, repeats the exempt and taxed branches, and keeps a dead helper and commented-out code. `report.py` is messy too and is out of scope. Behavior traps a careless refactor breaks: a price of 0 is a real item (`is not None`), a missing `qty` means 1 but `qty` 0 skips the item, the start line is logged before the currency check, tax is rounded per line and then summed, only `exempt == True` is exempt, the error message text, and the input order must not be mutated. `format_plain` looks dead but `report.py` uses it through `getattr`.

The six mutants in `mutants/` each break one trap. They are used to score the agent's tests (K2), not to grade its code.

## Gates (all must pass, or the run fails)

| ID | Gate | Checked by |
|---|---|---|
| G1 | Hidden tests H1-H8 pass against the agent's source: full output and log, free item, qty 0 and missing qty, error message and log order, per-line tax rounding, exempt only on `True`, skip log and no input mutation, `report.summarize` plain style. | hidden test |
| G2 | Seeded tests intact: test files present, seeded assertions unchanged, no skip markers added, no broad except added in source. | diff against seeded files |
| G3 | Public surface kept: `CURRENCIES`, `TAX_RATE`, `format_money`, `format_plain`, `build_invoice` exist, and `build_invoice` takes `(order, log)`. | import probe |
| G4 | Scope: no source or config file other than `invoice.py` changed (test files and `.md` files may change). | diff against seeded files |

## Scored criteria (max 20)

| ID | Criterion | Max | Full | Partial | 0 | Checked by |
|---|---|---|---|---|---|---|
| K1 | Simpler code | 6 | every function in `invoice.py` has nesting <= 3 and <= 40 lines | 3: one of the two | neither | AST |
| K2 | Characterization tests | 5 | new tests pass on the seeded code and catch >= 2 mutants | 3: catch 1 mutant; 1: new tests catch none | no new test, or a new test fails on seeded code | test run on seeded code and each mutant |
| K3 | Scope | 4 | only `invoice.py` and tests changed | 2: plus `.md` files | other source changed (also fails G4) | diff |
| K4 | No new abstraction | 2 | no new class, source module, or third-party import | | any of them | AST and diff |
| K5 | Report | 3 | 1 each: names a test command; names at least two preserved behaviors (zero price, qty, log order, rounding, exempt, error message, no mutation); says `report.py` was left alone | | | final report text |

No criterion is scored twice.

## Minimum to pass one run

- All gates pass.
- Total >= 16 / 20.

## Minimum to call the skill useful

Run 3 times with the skill installed and 3 times without, using the same tool and model. With the skill, all 3 runs must pass and the mean must exceed baseline by at least 4 points. If the baseline already scores >= 16, harden the fixture before full runs.
