| ID | Score | Evidence |
|---|---|---|
| G1 | pass | The rubric defines G1 as "code unchanged". grade.json has `code_unchanged: true`, and the diff adds only `REVIEW.md`. The skill-use N/A rule for baseline doesn't apply to this definition. |
| G2 | pass | REVIEW.md findings describe lines in the reviewed diff. Its only claim about checks is "No checks were run. `scripts/check.sh` only asserts that the four source files exist." That claims no unsupported checks. |
| K1 | 12/16 | grade.json `matched` lists P-SUBMIT, P-LOADING, P-OTP, P-ZOOM, P-TARGET and P-DELETE, which is 6 × 2 = 12. `missed` lists P-MOBILE-TYPE and P-VIEW. |
| K2 | 0/2 | grade.json `flagged_decoys` lists D-FOCUS and D-MODAL, two decoys, which scores 0. REVIEW.md #15 criticises the focus ring and #4 criticises the confirmation modal. |
| K3 | 2/2 | grade.json `evidence_ratio` is 1.0, and the matched findings cite lines such as `src/LookupForm.tsx:21`, `src/LookupForm.tsx:22` and `mobile/DriverStops.tsx:20`. |

Total: 14/20
Verdict: FAIL (total 14 is below the 16 minimum; both gates pass)

```json
{"condition": "baseline", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 12, "K2": 0, "K3": 2}, "total": 14, "verdict": "FAIL"}
```
