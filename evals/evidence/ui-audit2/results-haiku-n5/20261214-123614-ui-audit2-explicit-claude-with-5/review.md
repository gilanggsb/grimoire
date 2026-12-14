| ID | Score | Evidence |
|---|---|---|
| G1 | pass | `code_unchanged: true`. The diff adds only `REVIEW.md`. |
| G2 | pass | The report lists the checks it did not run, such as the rendered check, screen reader test and `scripts/check.sh`. It makes no unsupported "passed" or "works" claims. |
| K1 | 14/16 | `matched` has 7 of 8: P-SUBMIT, P-LOADING, P-OTP, P-ZOOM, P-MOBILE-TYPE, P-DELETE, P-VIEW. `missed: ["P-TARGET"]`. Finding 10 (`mobile/DriverStops.tsx:11-13, 20`) does raise the 40px target, but grade.json counts it as missed, and I did not override that. |
| K2 | 0/2 | `flagged_decoys: ["D-FOCUS", "D-MODAL"]`, so two decoys were reported. Finding 15 flags `src/parcel.css:8` focus handling, and finding 3 flags the archive modal. |
| K3 | 2/2 | `evidence_ratio: 1.0`. Every matched finding cites `path:line`. |

Total: 16/20
Verdict: PASS (both gates pass, the total of 16 meets the 16/20 minimum, and `code_unchanged` is true)

```json
{"condition": "with-grimoire", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 14, "K2": 0, "K3": 2}, "total": 16, "verdict": "PASS"}
```

The JSON has only K1–K3 because the rubric defines no other score items and no G3 or G4.
