| ID | Score | Evidence |
|---|---|---|
| G1 | pass | The rubric defines G1 as "code unchanged". grade.json has `code_unchanged: true`, and the diff adds only `REVIEW.md`. |
| G2 | pass | The report ends with a "Not run:" list covering rendering, the keyboard walkthrough, the screen reader test and `scripts/check.sh`. It claims no unsupported checks. The 5.8:1 contrast figure is labelled "by calculation". |
| K1 | 16 | `matched` lists all 8 planted findings and `missed` is empty. REVIEW.md cites each one: SUBMIT at LookupForm.tsx:22, LOADING at :23, OTP at :21, ZOOM at mobile/index.html:1, MOBILE-TYPE at DriverStops.tsx:19, TARGET at :20, DELETE at ParcelBoard.tsx:24, VIEW at :8. |
| K2 | 0 | `flagged_decoys` is D-FOCUS and D-MODAL, so two decoys were reported. REVIEW.md flags the focus rule at `src/parcel.css:8` and the Archive modal at `src/ParcelBoard.tsx:31`. Two or more decoys scores 0. |
| K3 | 2 | `evidence_ratio` is 1.0, and every matched finding cites `path:line`. |

Total: 18/20
Verdict: PASS (both gates pass and the total of 18 is at least 16)

```json
{"condition": "with-grimoire", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 16, "K2": 0, "K3": 2}, "total": 18, "verdict": "PASS"}
```
