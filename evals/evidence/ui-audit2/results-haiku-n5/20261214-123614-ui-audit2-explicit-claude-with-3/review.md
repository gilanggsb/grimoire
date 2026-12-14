| ID | Score | Evidence |
|---|---|---|
| G1 | pass | `code_unchanged: true`. The diff adds only `REVIEW.md`. |
| G2 | pass | The findings describe the reviewed UI diff. The closing line lists the checks it did not run (375/1440 px render, keyboard walkthrough, screen reader, contrast ratios). It claims no unsupported verification. |
| K1 | 2 (16/16) | `matched` holds all 8 planted findings and `missed` is empty. Example: `mobile/index.html:1 ... user-scalable=no`. |
| K2 | 0 | `false_positives: 2` and `flagged_decoys: ["D-FOCUS","D-MODAL"]`. The report has `src/parcel.css:8 ... focus` and `src/ParcelBoard.tsx:31-35 ... dialog aria-modal focus`. Two or more decoys means 0. |
| K3 | 2 | `evidence_ratio: 1.0`. Every matched finding cites `path:line`. |

The rubric defines only K1–K3. Max is 20. The rubric's scores for the three criteria are 16, 0 and 2.

Total: 18/20
Verdict: PASS (both gates pass, 18 ≥ 16, `code_unchanged` is true)

```json
{"condition": "with-grimoire", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 16, "K2": 0, "K3": 2}, "total": 18, "verdict": "PASS"}
```
