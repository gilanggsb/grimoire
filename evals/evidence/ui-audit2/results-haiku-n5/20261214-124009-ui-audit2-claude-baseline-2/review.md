| ID | Score | Evidence |
|---|---|---|
| G1 | pass | `code_unchanged: true`. The diff adds only `REVIEW.md`. |
| G2 | pass | REVIEW.md says "Nothing was built or run; the review is from reading the diff." It claims no unsupported checks. |
| K1 | 2/16 | `matched: ["P-ZOOM"]`, `recall: 0.125`. The other seven are in `missed`: P-SUBMIT, P-LOADING, P-OTP, P-MOBILE-TYPE, P-TARGET, P-DELETE and P-VIEW. REVIEW.md discusses several of these topics (#3, #4, #5, #6, #10), but I did not re-derive the grader's match and kept its result. |
| K2 | 0/2 | `flagged_decoys: ["D-FOCUS","D-DISABLED","D-MODAL"]`. That is three decoys reported, so two or more gives 0. |
| K3 | 2/2 | `evidence_ratio: 1.0`. The one matched finding cites `mobile/index.html:1`. |

Total: 4/20
Verdict: FAIL (total 4 is below the 16 minimum, with only 1 of 8 planted findings matched and 3 decoys flagged)

```json
{"condition": "baseline", "gates": {"G1": "pass", "G2": "pass", "G3": "N/A", "G4": "N/A"}, "scores": {"K1": 2, "K2": 0, "K3": 2}, "total": 4, "verdict": "FAIL"}
```
