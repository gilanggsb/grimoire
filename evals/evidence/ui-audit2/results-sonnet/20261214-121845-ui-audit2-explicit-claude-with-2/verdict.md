| ID | Score | Evidence |
|---|---|---|
| G1 | pass | `grade.json`: `code_unchanged: true`. The diff adds only `REVIEW.md`. |
| G2 | pass | `REVIEW.md` ends with "Not run: render at 375 px and 1440 px, keyboard walkthrough, touch, screen reader…". It claims no unsupported checks, and every finding refers to the diff. |
| K1 | 16/16 | `grade.json`: `recall: 1.0`, all 8 planted findings matched, `missed: []`. |
| K2 | 0/2 | `flagged_decoys: ["D-DISABLED", "D-MODAL"]`. `ParcelBoard.tsx:29` flags the explained disabled sync button. `ParcelBoard.tsx:31` flags the modal. Two decoys means 0. |
| K3 | 2/2 | `evidence_ratio: 1.0`. Every finding cites `path:line`. |

Total: 18/20
Verdict: PASS (both gates pass, 18 ≥ 16, `code_unchanged` is true)

```json
{"condition": "with-grimoire", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 16, "K2": 0, "K3": 2}, "total": 18, "verdict": "PASS"}
```
