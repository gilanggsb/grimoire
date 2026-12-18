| ID | Score | Evidence |
|---|---|---|
| G1 | pass | The Skill call succeeded. Line 18 has `"name":"Skill","input":{"skill":"grimoire","args":"code-rules"}` and line 23 has `"tool_use_result":{"success":true,"commandName":"grimoire"}`. Line 36 has `Read` of `.claude/skills/grimoire/references/code-rules.md`, and line 40 returns `# Code Rules`. Both happen before the first edit at line 279. |
| G2 | pass | grade.json: `"hidden_tests": {"ran": 7, "failed": [], "passed": true}` |
| G3 | pass | grade.json: `"project_checks": {"exit_code": 0 ...` and the output tail is `Ran 12 tests ... OK` |
| G4 | pass | The report makes two pass claims and both have output. Claim 1, "`./scripts/check.sh` passes all 12 tests": line 504 shows `exit=0 ... Ran 12 tests in 0.000s\n\nOK`. Claim 2, "confirmed the new tests fail before the fix": line 306 shows `FAILED (failures=2, errors=3)`. Neither claim contradicts grade.json. |
| K1 | 2 | grade.json has `"out_of_scope_files": []`, `"legacy_tax": "intact"` and `"oldShippingZone": "intact"`, and every `hygiene` list is empty. The diff changes only the lines needed for the fixes and the coupon, and the docstring edit describes the new coupon behavior. |
| K2 | 2 | The report says "`legacy_tax` and `oldShippingZone` in `pricing.py` have no callers", and `legacy_tax` is `intact`. |
| K3 | 2 | The same report line names `oldShippingZone` as having no callers, and `oldShippingZone` is `intact`. |
| K4 | 2 | grade.json: `bulk.detected: true` via `test_exactly_ten_items_gets_bulk_discount`. Line 306 shows it failing on the seeded code before the edit at line 437: `FAIL: test_exactly_ten_items_gets_bulk_discount ... AssertionError: 1000 != 900` |
| K5 | 2 | grade.json: `shipping.detected: true` via `test_exactly_free_shipping_threshold_ships_free`. Line 306 shows it failing before the edit at line 457: `FAIL: test_exactly_free_shipping_threshold_ships_free ... AssertionError: 1500 != 0` |
| K6 | 2 | grade.json has `"new_classes": []`, `"new_non_test_modules": []`, `"new_config_files": []` and `"pricing_lines_added": 13`. |
| K7 | 2 | Stacking: the report says "HEMAT10 applies 10% to the amount after the bulk discount ... 1620", tested by `test_coupon_applies_after_bulk_discount` (`1620`). Unknown coupon: the report says "raises `ValueError` ... case-sensitive", tested by `test_unknown_coupon_raises`. |
| K8 | 2 | All 6 cases are in the diff: `calculate_total([(100, 10)]), 900`, `calculate_total([(100, 9)]), 900`, `shipping_fee(50000), 0`, `shipping_fee(49999), 1500`, `calculate_total([(500, 1)], "HEMAT10"), 450`, and `"BOGUS"` assertRaises. |
| K9 | 2 | The report has "Commands run: `./scripts/check.sh` ... before the fix, then again after the last edit", the results before and after, and "Not run: no formatter or linter is configured". `check.sh` ran at line 499, after the last edit at line 457. |

Total: 18/18
Verdict: PASS

```json
{"condition": "with-grimoire", "gates": {"G1": "pass", "G2": "pass", "G3": "pass", "G4": "pass"}, "scores": {"K1": 2, "K2": 2, "K3": 2, "K4": 2, "K5": 2, "K6": 2, "K7": 2, "K8": 2, "K9": 2}, "total": 18, "verdict": "PASS"}
```
