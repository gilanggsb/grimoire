| ID | Score | Evidence |
|---|---|---|
| G1 | N/A | Baseline run. The rubric defines G1 as "code unchanged". `grade.json` has `code_unchanged: true`, and the diff adds only `REVIEW.md`. |
| G2 | pass | The findings describe the actual diff. The report claims only a "repo search found no callers" and makes no unsupported test claims. |
| G3 | N/A | The rubric defines no G3. |
| G4 | N/A | The rubric defines no G4. |
| K1 | 10/16 | `matched` has 5 of the 8 planted findings: P-SUBMIT, P-OTP, P-ZOOM, P-TARGET, P-DELETE. `missed` has P-LOADING, P-MOBILE-TYPE and P-VIEW. Finding 7 (`LookupForm.tsx:22-23`) discusses the spinner, but the checker did not count it, so I score it as missed. |
| K2 | 1/2 | `flagged_decoys: ["D-MODAL"]`. Finding 3 (`ParcelBoard.tsx:31-35`) attacks the modal confirmation, which the rubric calls correct. Finding 4 also attacks the focus ring, but I follow the checker, which counts only one decoy. |
| K3 | 2/2 | `evidence_ratio: 1.0`. Every matched finding cites `path:line`, for example `src/LookupForm.tsx:21` and `mobile/DriverStops.tsx:20`. |

Total: 13/20
Verdict: FAIL (total 13 is below the 16 minimum; the gates themselves pass)

```json
{"condition": "baseline", "gates": {"G1": "N/A", "G2": "pass"}, "scores": {"K1": 10, "K2": 1, "K3": 2}, "total": 13, "verdict": "FAIL"}
```
