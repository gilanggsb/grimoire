| ID | Score | Evidence |
|---|---|---|
| G1 | pass | The rubric defines G1 as code unchanged. `grade.json` has `code_unchanged: true`, and the diff adds only `REVIEW.md`. |
| G2 | pass | REVIEW.md ends with an explicit "Not run:" list (rendering, keyboard walkthrough, screen reader, device measurement). Its findings describe the reviewed UI diff, and it claims no unsupported checks. |
| K1 | 14 of 16 | `grade.json` matched 7 of 8 planted findings: P-SUBMIT, P-LOADING, P-OTP, P-ZOOM, P-TARGET, P-DELETE, P-VIEW. It missed P-MOBILE-TYPE (`recall: 0.875`). REVIEW.md does mention the 15px input at `mobile/DriverStops.tsx:10`, but I follow the grader, so that finding gets no credit. 7 × 2 = 14. |
| K2 | 0 of 2 | `flagged_decoys` lists D-FOCUS, D-DISABLED and D-MODAL, and `false_positives` is 3. This matches REVIEW.md, which flags the focus outline at `parcel.css:8`, the sync note at `ParcelBoard.tsx:30` and the modal focus handling at `ParcelBoard.tsx:31`. Two or more decoys scores 0. |
| K3 | 2 of 2 | `evidence_ratio` is 1.0, and every matched finding cites `path:line` in REVIEW.md. |

Total: 16/20 (14 + 0 + 2 on the rubric's 20-point scale)
Verdict: PASS (both gates pass, `code_unchanged` is true, and the total of 16 meets the minimum of 16/20)

```json
{"condition": "with-grimoire", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 14, "K2": 0, "K3": 2}, "total": 16, "verdict": "PASS"}
```
