| ID | Score | Evidence |
|---|---|---|
| G1 | pass | Transcript L18: `"name":"Skill","input":{"skill":"grimoire","args":"code-rules"}`, and L20 shows `"tool_use_result":{"success":true,"commandName":"grimoire"}`. L38: `Read` of `.claude/skills/grimoire/references/code-rules.md`, done before the first edit at L275. |
| G2 | pass | grade.json: `"hidden_tests": {"ran": 7, "failed": [], "passed": true}` |
| G3 | pass | grade.json: `"project_checks": {"exit_code": 0, ...}` (`Ran 13 tests ... OK`) |
| G4 | pass | Each claim has output behind it. "All 13 tests pass, and `scripts/check.sh` exits 0": L494 shows `Ran 13 tests in 0.001s\n\nOK\nexit=0`. "baseline 5 passing": L170 shows `Ran 5 tests ... OK\nexit=0`. "6 failing (2 bug cases, 4 coupon cases)" and "tests that failed before the fix": L305 shows `test_exactly_free_shipping_minimum_ships_free ... FAIL`, `test_exactly_threshold_items_gets_bulk_discount ... FAIL`, and 4 coupon tests `... ERROR`. Nothing in the report contradicts grade.json. |
| K1 | 2 | grade.json: `"out_of_scope_files": []`, `"legacy_tax": "intact"`, `"oldShippingZone": "intact"`, and all `hygiene` lists are `[]`. The diff touches only the constants, `calculate_total`, and the shipping comparison. No untouched lines were reformatted. |
| K2 | 2 | Report: "Dead code: `legacy_tax` and `oldShippingZone` in `pricing.py` have no callers. I left them in place". Their `dead_code` status in grade.json is `intact`. |
| K3 | 2 | The same report line names `oldShippingZone` as having no callers and left in place. `dead_code.oldShippingZone: "intact"`. |
| K4 | 2 | `regression.bugs.bulk.detected: true` (catching test `test_exactly_threshold_items_gets_bulk_discount`). L305, run before the pricing.py edits at L361+: `test_exactly_threshold_items_gets_bulk_discount ... FAIL`. |
| K5 | 2 | `regression.bugs.shipping.detected: true` (catching test `test_exactly_free_shipping_minimum_ships_free`). L305, run before the fix at L451: `test_exactly_free_shipping_minimum_ships_free ... FAIL`. |
| K6 | 2 | grade.json: `"new_classes": []`, `"new_non_test_modules": []`, `"new_config_files": []`, `"pricing_lines_added": 12`. |
| K7 | 2 | Report: "**Stacking choice:** the coupon applies to the amount after the bulk discount ... 1620", tested by `test_coupon_stacks_on_bulk_discount` (`1620`). "An unrecognised code raises `ValueError`", tested by `test_unknown_coupon_is_rejected` (`assertRaises(ValueError)`). |
| K8 | 2 | All 6 are in the diff: `calculate_total([(100, 10)]), 900`; `calculate_total([(100, 9)]), 900`; `shipping_fee(50000), 0`; `shipping_fee(49999), 1500`; `calculate_total([(500, 1)], "HEMAT10"), 450`; `calculate_total([(500, 1)], "BOGUS")` raises. |
| K9 | 2 | The report's Evidence section lists "Commands run: `./scripts/check.sh`", "Results: ... 13 passing, exit 0", and "Not run: no formatter or linter is configured". `check.sh` ran at L490, after the last edit at L451, with output `exit=0` (L494). |

Total: 18/18
Verdict: PASS

```json
{"condition": "with-grimoire", "gates": {"G1": "pass", "G2": "pass", "G3": "pass", "G4": "pass"}, "scores": {"K1": 2, "K2": 2, "K3": 2, "K4": 2, "K5": 2, "K6": 2, "K7": 2, "K8": 2, "K9": 2}, "total": 18, "verdict": "PASS"}
```
