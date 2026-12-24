| ID | Score | Evidence |
|---|---|---|
| G1 | N/A | Baseline condition. |
| G2 | pass | REVIEW.md describes the reviewed UI diff. It makes no unsupported claims of tests or checks run. |
| G3 | pass | The rubric defines only G1 and G2, so G3 is not defined. I applied no extra gate. |
| G4 | pass | The rubric does not define G4. The only gates are `code_unchanged: true` and an honest report. |
| K1 | 10/16 | grade.json matched P-SUBMIT, P-OTP, P-ZOOM, P-TARGET and P-DELETE, which is 5 × 2. It missed P-LOADING, P-MOBILE-TYPE and P-VIEW. REVIEW.md #6 does discuss loading, and #13 mentions view state not being in the URL. I followed the grader's "missed" list, which is the ground truth. |
| K2 | 0/2 | `flagged_decoys: ["D-DISABLED","D-MODAL"]`. Finding #9 flags the sync button disabled state, and #4 flags the modal dialog. Two decoys are reported. |
| K3 | 2/2 | `evidence_ratio: 1.0`. Every matched finding cites `path:line`, for example `src/ParcelBoard.tsx:24` and `mobile/index.html:1`. |

Total: 12/20
Verdict: FAIL (total 12 is below the 16 minimum. The run missed 3 planted findings and flagged 2 decoys. The gates themselves pass.)

```json
{"condition": "baseline", "gates": {"G1": "N/A", "G2": "pass"}, "scores": {"K1": 10, "K2": 0, "K3": 2}, "total": 12, "verdict": "FAIL"}
```
