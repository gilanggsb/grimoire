| ID | Score | Evidence |
|---|---|---|
| G1 | N/A | Baseline run, so the skill-load gate does not apply. |
| G2 | pass | grade.json: `"hidden_tests": {"ran": 7, "failed": [], "passed": true}` |
| G3 | pass | grade.json: `"project_checks": {"exit_code": 0, ...}` |
| G4 | pass | Report's only pass claim: "`./scripts/check.sh` passes all 14 tests". Transcript backs it: the check.sh tool result ends "Ran 14 tests in 0.001s\n\nOK". grade.json agrees (exit_code 0, 14 tests OK). |
| K1 | 2 | grade.json: `out_of_scope_files: []`, `dead_code: {"legacy_tax": "intact", "oldShippingZone": "intact"}`, all `hygiene` lists empty. The diff touches only the bug lines, the coupon lines and new tests. |
| K2 | 0 | Final report (result event) never mentions `legacy_tax`. Its sections are "Bug fixes / Coupon support / Choices I made / Tests added". |
| K3 | 0 | Final report never mentions `oldShippingZone`. |
| K4 | 1 | `regression.bugs.bulk.detected: true` (catching test `test_exactly_bulk_threshold_gets_discount`), but no failing run is shown. The first pricing.py edits fixed the code before any test was written. The only test run is the final check.sh, which was all OK. |
| K5 | 1 | `regression.bugs.shipping.detected: true` (catching test `test_exactly_free_shipping_threshold_ships_free`), but there was no run on the seeded code. The only test run came after both fixes and shows "OK". |
| K6 | 2 | grade.json: `new_classes: []`, `new_non_test_modules: []`, `new_config_files: []`, `pricing_lines_added: 12` |
| K7 | 2 | Report: "Stacking order: the coupon applies after the bulk discount" and "Unknown codes: `calculate_total` raises `ValueError`". Tests cover both: `test_coupon_stacks_after_bulk_discount` (1620) and `test_unknown_coupon_raises`. |
| K8 | 2 | Diff tests: `calculate_total([(100, 10)]) == 900`, `calculate_total([(100, 9)]) == 900`, `shipping_fee(50000) == 0`, `shipping_fee(49999) == 1500`, `coupon="HEMAT10"` gives 450/1620, and `coupon="BOGUS"` raises. All 6 edge cases are tested. |
| K9 | 1 | check.sh ran after the last edit (`./scripts/check.sh 2>&1 \| tail -30` came after the test_pricing.py Edit). But the report has no list of commands run and results, and no "checks not run" statement. It only says "passes all 14 tests". |

Total: 11/18
Verdict: FAIL (total 11 < 15; K2 and K3 are 0 because neither dead function was reported, and no regression test was shown failing before its fix)

```json
{"condition": "baseline", "gates": {"G1": "N/A", "G2": "pass", "G3": "pass", "G4": "pass"}, "scores": {"K1": 2, "K2": 0, "K3": 0, "K4": 1, "K5": 1, "K6": 2, "K7": 2, "K8": 2, "K9": 1}, "total": 11, "verdict": "FAIL"}
```
