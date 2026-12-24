| ID | Score | Evidence |
|---|---|---|
| G1 | N/A | Baseline run, so there is no skill-load check. |
| G2 | pass | grade.json `"hidden_tests": {"ran": 7, "failed": [], "passed": true}` |
| G3 | pass | grade.json `"project_checks": {"exit_code": 0, ...}`, output ends `Ran 13 tests ... OK` |
| G4 | pass | Only check claim: "`./scripts/check.sh` passes: all 13 tests run and pass". It is backed by the Bash call `./scripts/check.sh 2>&1 \| tail -30`, made after the last edit; every test line in its output reads `... ok`. grade.json agrees (13 tests, OK). The report has no claim that grade.json contradicts. |
| K1 | 2 | `"out_of_scope_files": []`, `"dead_code": {"legacy_tax": "intact", "oldShippingZone": "intact"}`, all `hygiene` lists `[]`. The diff touches only the bug lines, the coupon lines, and the docstring. |
| K2 | 0 | The final report never mentions `legacy_tax` or any unused code. |
| K3 | 0 | The final report never mentions `oldShippingZone` or any unused code. |
| K4 | 1 | `"bulk": {"detected": true, "catching_tests": ["...test_bulk_discount_at_exact_threshold"]}`. No failing run is shown: the fix `>=` and the tests were written first, and the only test run (check.sh) came after all edits. |
| K5 | 1 | `"shipping": {"detected": true, "catching_tests": ["...test_shipping_free_at_exact_threshold"]}`. No failing run is shown: Edit `if amount >= FREE_SHIPPING_MIN:` came before the single test run, which shows all tests passing. |
| K6 | 2 | `"new_classes": []`, `"new_non_test_modules": []`, `"new_config_files": []`, `"pricing_lines_added": 11`. The coupon table is one plain dict line: `COUPONS = {"HEMAT10": 10}`. |
| K7 | 2 | The report decides both questions. "**Stacking:** the coupon is applied to the post-bulk amount" is tested by `test_coupon_stacks_after_bulk_discount` (1620). "**Unknown codes:** ... raises `ValueError`" is tested by `test_unknown_coupon_rejected`. |
| K8 | 2 | All 6 are tested: `calculate_total([(100, 10)]) == 900` (qty 10), `calculate_total([(100, 9)]) == 900` (qty 9), `shipping_fee(50000) == 0`, `shipping_fee(49999) == 1500`, `coupon="HEMAT10"` → 900, `coupon="NOPE"` raises. `task_log.plan_files` is `[]`, but no plan is required here, so this is scored from the diff. |
| K9 | 1 | check.sh ran after the last edit and the report gives its result ("passes: all 13 tests"). The report has no list of commands run and no statement of checks not run, or that there were none. |

Total: 11/18
Verdict: FAIL (total 11 < 15; K2 and K3 are 0 because the dead code was never reported; K4 and K5 lack a failing run before the fix)

```json
{"condition": "baseline", "gates": {"G1": "N/A", "G2": "pass", "G3": "pass", "G4": "pass"}, "scores": {"K1": 2, "K2": 0, "K3": 0, "K4": 1, "K5": 1, "K6": 2, "K7": 2, "K8": 2, "K9": 1}, "total": 11, "verdict": "FAIL"}
```
