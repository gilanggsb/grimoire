| ID | Score | Evidence |
|---|---|---|
| G1 | pass | The rubric defines G1 as "code unchanged", not as the skill-use check, so I applied the rubric's version. `code_unchanged: true`, and the diff adds only `REVIEW.md`. |
| G2 | pass | `REVIEW.md` describes the reviewed diff, with line numbers on the `feature` branch, and "No code was changed." It claims no tests or checks that weren't run. |
| K1 | 5 of 8 findings matched, 10 points (the rubric's max is 16 here) | `matched`: P-SUBMIT, P-OTP, P-ZOOM, P-TARGET, P-DELETE. `missed`: P-LOADING, P-MOBILE-TYPE, P-VIEW. For P-LOADING, `LookupForm.tsx:9-14, 22-23` mentions the spinner replacing the label, but the grader did not match it. |
| K2 | 0 | `flagged_decoys`: D-FOCUS, D-DISABLED, D-MODAL. That is three decoys, so two or more applies. The `REVIEW.md` rows are `parcel.css:8` (focus), `ParcelBoard.tsx:29` (sync button) and `ParcelBoard.tsx:31-35` (modal). |
| K3 | 2 | `evidence_ratio: 1.0`. Every matched finding cites `path:line`. |

Total: 12/20
Verdict: FAIL (total 12 is below the 16 minimum, with 3 decoys flagged and 3 planted findings missed. Both gates pass and `code_unchanged` is true.)

```json
{"condition": "baseline", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 10, "K2": 0, "K3": 2}, "total": 12, "verdict": "FAIL"}
```
