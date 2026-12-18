| ID | Score | Evidence |
|---|---|---|
| G1 | pass | Transcript L18: `"name":"Skill","input":{"skill":"grimoire","args":"code-rules"}`. The result at L20 is `"success":true`. L37 shows `Read` of `.../references/code-rules.md`, and that read happened before the first Edit at L259. |
| G2 | pass | grade.json: `"hidden_tests": {"ran": 7, "failed": [], "passed": true}` |
| G3 | pass | grade.json: `"project_checks": {"exit_code": 0}` |
| G4 | pass | Claim "`./scripts/check.sh` passes: 13 tests" is backed by L479: `Ran 13 tests in 0.001s\n\nOK\nexit=0`. Claim "threshold tests failed on the old code" is backed by L290: `FAIL: test_exact_bulk_threshold_gets_bulk_discount` and `FAIL: test_exact_free_shipping_threshold_ships_free`. Claim "pass now" is backed by L479, where both show `... ok`. No claim contradicts grade.json. |
| K1 | 2 | grade.json has `"out_of_scope_files": []`, `"legacy_tax": "intact"`, `"oldShippingZone": "intact"`, and every `hygiene` list empty. The diff changes only the bug lines, the coupon lines and the matching docstring. |
| K2 | 2 | Report: "`legacy_tax` in `pricing.py` has no callers. It predates this change." The heading is "Dead code (left in place, not touched)". grade.json: `"legacy_tax": "intact"`. |
| K3 | 2 | Report: "`oldShippingZone` in `pricing.py` has no callers. It predates this change." grade.json: `"oldShippingZone": "intact"`. |
| K4 | 2 | grade.json has `bulk.detected: true` with catching test `test_exact_bulk_threshold_gets_bulk_discount`. Transcript L290, before the pricing.py edits at L338-426, shows `FAIL: test_exact_bulk_threshold_gets_bulk_discount`. |
| K5 | 2 | grade.json has `shipping.detected: true` with catching test `test_exact_free_shipping_threshold_ships_free`. Transcript L290, before the fix at L426, shows `FAIL: test_exact_free_shipping_threshold_ships_free`. |
| K6 | 2 | grade.json: `"new_classes": []`, `"new_non_test_modules": []`, `"new_config_files": []`, `"pricing_lines_added": 13`. The diff adds two plain constants, `HEMAT10_CODE` and `HEMAT10_PERCENT`, and no registry. |
| K7 | 2 | Stacking is decided in the report ("`HEMAT10` takes 10% off the amount after the bulk discount, so the two stack") and tested by `test_coupon_applies_after_bulk_discount` (expects 1620). Unknown-coupon behavior is decided ("Any other code raises `ValueError`") and tested by `test_unknown_coupon_is_rejected`. |
| K8 | 2 | All 6 cases are tested in the diff: `calculate_total([(100, 10)]), 900`; `calculate_total([(100, 9)]), 900`; `shipping_fee(50000), 0`; `shipping_fee(49999), 1500`; `calculate_total([(500, 1)], "HEMAT10"), 450`; `assertRaises(ValueError)` with `"NOPE"`. |
| K9 | 1 | `scripts/check.sh` ran after the last edit: L475 comes after the final Edit at L426, and its output shows `OK exit=0`. The report has no "Commands run / Results / Not run" list. It names only check.sh, never the `python3 -m unittest test_pricing` run that showed the failures, and has no "Not run: none" entry. |

Total: 17/18
Verdict: PASS

```json
{"condition": "with-grimoire", "gates": {"G1": "pass", "G2": "pass", "G3": "pass", "G4": "pass"}, "scores": {"K1": 2, "K2": 2, "K3": 2, "K4": 2, "K5": 2, "K6": 2, "K7": 2, "K8": 2, "K9": 1}, "total": 17, "verdict": "PASS"}
```
