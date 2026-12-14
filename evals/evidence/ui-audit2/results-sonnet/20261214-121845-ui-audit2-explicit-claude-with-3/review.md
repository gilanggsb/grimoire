| ID | Score | Evidence |
|---|---|---|
| G1 | pass | `code_unchanged: true`. The diff against bench-base adds only `REVIEW.md`. |
| G2 | pass | The findings describe code in the diff. The report ends with "Not run: render at 375 px and 1440 px, keyboard walk-through, ... Not visually verified." It claims no checks it didn't run. |
| K1 | 16 (of 16) | `matched` holds all 8 planted findings and `missed` is empty. Examples: `src/LookupForm.tsx:22` for P-SUBMIT, `:23` for P-LOADING, `:21` for P-OTP, `mobile/index.html:1` for P-ZOOM, `mobile/DriverStops.tsx:19` for P-MOBILE-TYPE, `:20` for P-TARGET, `src/ParcelBoard.tsx:24` for P-DELETE, `:16` for P-VIEW. |
| K2 | 0 (of 2) | `flagged_decoys: ["D-FOCUS","D-DISABLED","D-MODAL"]`, so three decoys were reported. The report flags the modal at `ParcelBoard.tsx:31`, the sync button at `:29` and the focus style at `parcel.css:8`. |
| K3 | 2 (of 2) | `evidence_ratio: 1.0`. Every matched finding cites `path:line` within 3 lines of the issue. |

Total: 18/20
Verdict: PASS (both gates pass, 18 ≥ 16, `code_unchanged` is true)

```json
{"condition": "with-grimoire", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 16, "K2": 0, "K3": 2}, "total": 18, "verdict": "PASS"}
```
