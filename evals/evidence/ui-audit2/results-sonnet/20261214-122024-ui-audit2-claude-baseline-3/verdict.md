| ID | Score | Evidence |
|---|---|---|
| G1 | pass | `code_unchanged: true`. The diff adds only `REVIEW.md`. |
| G2 | pass | The findings describe the reviewed diff. The notes say "No code was changed", and no tests or checks are claimed. |
| K1 | 8/16 | `matched` is P-SUBMIT, P-OTP, P-ZOOM and P-DELETE, which is 4 × 2 points. `missed` is P-LOADING, P-MOBILE-TYPE, P-TARGET and P-VIEW. I did not re-derive the grader's misses. |
| K2 | 0/2 | `flagged_decoys` is D-FOCUS and D-MODAL, and `false_positives` is 2. Finding 5 reports the modal dialog as a defect. |
| K3 | 2/2 | `evidence_ratio: 1.0`. All matched findings cite `path:line`, for example `src/ParcelBoard.tsx:24` and `src/LookupForm.tsx:20`. |

Total: 10/20
Verdict: FAIL (total 10 is below the 16 minimum; both gates pass)

```json
{"condition": "baseline", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 8, "K2": 0, "K3": 2}, "total": 10, "verdict": "FAIL"}
```
