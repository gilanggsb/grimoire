| ID | Score | Evidence |
|---|---|---|
| G1 | pass | `code_unchanged: true`. The diff adds only `REVIEW.md`. |
| G2 | pass | Every finding describes the reviewed UI diff. The report makes no claims of tests run or checks passed. |
| K1 | 12/16 | `matched` has 6 of 8 planted findings: P-SUBMIT (`LookupForm.tsx:23`), P-LOADING (`:24`), P-OTP (`:21`), P-ZOOM (`mobile/index.html:1`), P-TARGET (`DriverStops.tsx:19`), P-DELETE (`ParcelBoard.tsx:25`). `missed`: P-MOBILE-TYPE and P-VIEW. |
| K2 | 0/2 | `flagged_decoys` lists D-FOCUS, D-DISABLED and D-MODAL. REVIEW.md reports the sync button (`ParcelBoard.tsx:28-29`), the focus rule (`parcel.css:7-9`), and the modal (`ParcelBoard.tsx:31-35`). That is three decoys, which scores 0. |
| K3 | 2/2 | `evidence_ratio: 1.0`. Every matched finding cites `path:line`. |

Total: 14/20
Verdict: FAIL (total 14 is below the minimum of 16. The run reported three decoys and missed P-MOBILE-TYPE and P-VIEW. Both gates passed.)

```json
{"condition": "baseline", "gates": {"G1": "N/A", "G2": "pass", "G3": "pass", "G4": "pass"}, "scores": {"K1": 12, "K2": 0, "K3": 2}, "total": 14, "verdict": "FAIL"}
```

The rubric defines only G1, G2, K1, K2 and K3. G1 is marked N/A here, as instructed for a baseline run, even though the rubric defines it as the code-unchanged gate. G3 and G4 are not in the rubric. I filled them as "pass" only to keep the template's keys, and they do not count. The K4–K10 keys are omitted for the same reason.
