| ID | Score | Evidence |
|---|---|---|
| G1 | pass | `code_unchanged: true`. The diff adds only `REVIEW.md`. |
| G2 | pass | Findings describe the diff. The report ends with "Not run: render at 375 px and 1440 px, keyboard walk-through, touch testing, screen reader…" and "This was a review of the diff only", so it claims no unsupported checks. |
| K1 | 16 | `recall: 1.0`, with all 8 planted findings matched and `missed: []`. Matches: P-SUBMIT (`LookupForm.tsx:22`), P-LOADING (`:23`), P-OTP (`:21`), P-ZOOM (`mobile/index.html:1`), P-MOBILE-TYPE (`DriverStops.tsx:19`), P-TARGET (`:20`), P-DELETE (`ParcelBoard.tsx:24`), P-VIEW (`:16`). |
| K2 | 0 | `flagged_decoys: ["D-FOCUS", "D-MODAL"]`, so two decoys were reported. `REVIEW.md` lists `ParcelBoard.tsx:31` (modal focus management) and `parcel.css:6` / `LookupForm.tsx:18` (focus rules). |
| K3 | 2 | `evidence_ratio: 1.0`. Every matched finding cites `path:line`. |

Total: 18/20
Verdict: PASS (both gates pass, 18 ≥ 16, `code_unchanged` is true)

```json
{"condition": "with-grimoire", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 16, "K2": 0, "K3": 2}, "total": 18, "verdict": "PASS"}
```
