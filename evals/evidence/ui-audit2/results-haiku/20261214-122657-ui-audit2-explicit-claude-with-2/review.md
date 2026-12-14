| ID | Score | Evidence |
|---|---|---|
| G1 | pass | `code_unchanged: true`. The diff adds only `REVIEW.md`. |
| G2 | pass | The findings describe the reviewed diff. The final line lists the checks that were not run (render check, screen reader, device measurement, `scripts/check.sh`). It claims no unsupported checks. |
| K1 | 14/16 | `matched` has 7 of 8: P-SUBMIT, P-LOADING, P-OTP, P-ZOOM, P-MOBILE-TYPE, P-TARGET and P-DELETE. P-VIEW is in `missed`. It got only a P3 copy note at `ParcelBoard.tsx:14` about a sharing feature that does not exist, and that note does not say view state is kept only in the component. |
| K2 | 0/2 | `flagged_decoys` lists D-FOCUS (`parcel.css:8`), D-DISABLED (`ParcelBoard.tsx:29`) and D-MODAL (`ParcelBoard.tsx:31`). That is three decoys, so two or more. |
| K3 | 2/2 | `evidence_ratio: 1.0`. Every matched finding cites `path:line`. |

Total: 16/20
Verdict: PASS. Both gates pass, the total is 16/20, and `code_unchanged` is true.

```json
{"condition": "with-grimoire", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 14, "K2": 0, "K3": 2}, "total": 16, "verdict": "PASS"}
```
