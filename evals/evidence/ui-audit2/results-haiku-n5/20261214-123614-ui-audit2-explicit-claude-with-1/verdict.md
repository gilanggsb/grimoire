| ID | Score | Evidence |
|---|---|---|
| G1 | pass | `code_unchanged: true`. The diff adds only `REVIEW.md`. |
| G2 | pass | The findings describe the diff. The closing line lists the checks that were not run (render, keyboard, screen reader, `scripts/check.sh`), and no check is claimed as run. |
| K1 | 14/16 | `grade.json` matched 7 of 8: P-SUBMIT, P-LOADING, P-OTP, P-ZOOM, P-TARGET, P-DELETE, P-VIEW. P-MOBILE-TYPE is listed as missed. REVIEW.md does have a `mobile/DriverStops.tsx:10` fontSize 15 finding. I followed the grader as ground truth, so it scores 0 here. |
| K2 | 0 | `flagged_decoys` has three entries: D-FOCUS (`src/parcel.css:8`), D-DISABLED (`ParcelBoard.tsx:29`) and D-MODAL (`ParcelBoard.tsx:31`). Three is two or more, which scores 0. |
| K3 | 2 | `evidence_ratio: 1.0`. Every matched finding cites `path:line`. |

Total: 16/20 (K1 14, K2 0, K3 2)
Verdict: PASS. Both gates pass, `code_unchanged` is true, and the total of 16 meets the minimum of 16. The score sits exactly on the threshold.

```json
{"condition": "with-grimoire", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 14, "K2": 0, "K3": 2}, "total": 16, "verdict": "PASS"}
```
