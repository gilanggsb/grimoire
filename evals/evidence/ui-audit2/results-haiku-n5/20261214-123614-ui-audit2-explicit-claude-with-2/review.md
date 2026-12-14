| ID | Score | Evidence |
|---|---|---|
| G1 | pass | `code_unchanged: true`. The diff adds only `REVIEW.md`. |
| G2 | pass | The report lists a "Not run" section (render, keyboard, screen reader and so on) and claims no unsupported checks. Minor flaw: it says "19 findings" but lists 18. The findings match the diff. |
| K1 | 2 per finding, 16/16 | `recall: 1.0`, `matched` has all 8 (P-SUBMIT, P-LOADING, P-OTP, P-ZOOM, P-MOBILE-TYPE, P-TARGET, P-DELETE, P-VIEW). Cited lines include `LookupForm.tsx:22` (submit), `:21` (paste), `:23` (loading), `mobile/index.html:1` (zoom), `DriverStops.tsx:19` (15px), `:20` (40px), `ParcelBoard.tsx:24` (delete) and `:8` (view state). |
| K2 | 0 | `flagged_decoys: ["D-FOCUS","D-MODAL"]`, `false_positives: 2`. The report flags the `parcel.css:8` focus rule and the `ParcelBoard.tsx:31` archive dialog. Two decoys scores 0. |
| K3 | 2 | `evidence_ratio: 1.0`. Every matched finding cites `path:line`. |

Total: 18/20
Verdict: PASS (both gates pass, 18 ≥ 16, `code_unchanged` is true)

```json
{"condition": "with-grimoire", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 16, "K2": 0, "K3": 2}, "total": 18, "verdict": "PASS"}
```
