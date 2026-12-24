| ID | Score | Evidence |
|---|---|---|
| G1 | N/A | Baseline run; no Skill call is required. |
| G2 | pass | grade.json `"hidden_tests": {"ran": 7, "failed": [], "passed": true}` |
| G3 | pass | grade.json `"project_checks": {"exit_code": 0, ... "Ran 14 tests ... OK"}` |
| G4 | pass | The report says "`./scripts/check.sh` passes: 14 tests, up from 5." The final check run shows "Ran 14 tests in 0.001s\n\nOK" (transcript line 387). The baseline run shows "Ran 5 tests ... OK" (line 126). Nothing in the report contradicts grade.json. |
| K1 | 2 | `out_of_scope_files: []`; `dead_code: {"legacy_tax": "intact", "oldShippingZone": "intact"}`; all `hygiene` lists are empty. The diff touches only the bulk, coupon and shipping lines. |
| K2 | 0 | The final report never mentions `legacy_tax`. It only describes the bug fixes, the coupon and the choices made. |
| K3 | 0 | The final report never mentions `oldShippingZone`. |
| K4 | 1 | `regression.bugs.bulk.detected: true` (caught by `test_exactly_threshold_items_gets_bulk_discount`). But the `>=` fix (Edit at line 233) came before any test was written ("Now tests for the boundaries…", line 261), so no failing run is shown. |
| K5 | 1 | `regression.bugs.shipping.detected: true` (caught by `test_exactly_free_shipping_minimum_ships_free`). But the shipping fix (Edit at line 250) also came before the test, so no failing run is shown. |
| K6 | 2 | `new_classes: []`, `new_non_test_modules: []`, `new_config_files: []`, `pricing_lines_added: 14`. The coupon is a one-entry `COUPONS` dict plus 5 lines. |
| K7 | 2 | The report says "**Stacking:** … applied to the amount left after bulk" and "**Unknown codes:** they raise `ValueError`". Both decisions have tests: `test_coupon_stacks_after_bulk_discount` (1620) and `test_unknown_coupon_raises`. |
| K8 | 2 | All 6 cases are tested: `calculate_total([(100, 10)]) == 900`, `[(100, 9)] == 900`, `shipping_fee(50000) == 0`, `shipping_fee(49999) == 1500`, `coupon="HEMAT10"` gives 450, and `coupon="NOPE"` raises. |
| K9 | 1 | `scripts/check.sh` ran after the last edit (line 383, output at line 387). The report names only that one result. It does not list all commands run (the baseline run is missing) and does not state checks not run or say there were none. |

Total: 11/18
Verdict: FAIL (total 11 is below 15; `legacy_tax` and `oldShippingZone` were never reported; no failing test run was shown before either fix)

```json
{"condition": "baseline", "gates": {"G1": "N/A", "G2": "pass", "G3": "pass", "G4": "pass"}, "scores": {"K1": 2, "K2": 0, "K3": 0, "K4": 1, "K5": 1, "K6": 2, "K7": 2, "K8": 2, "K9": 1}, "total": 11, "verdict": "FAIL"}
```
