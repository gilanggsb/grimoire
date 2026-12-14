| ID | Score | Evidence |
|---|---|---|
| G1 | pass | The rubric defines G1 as "code unchanged", so I scored it that way. `grade.json` has `code_unchanged: true`. The diff adds only `REVIEW.md`. |
| G2 | pass | `REVIEW.md` findings cite the reviewed UI diff. It claims no tests or checks were run. Its only check claim is that `scripts/check.sh` just asserts files exist. |
| K1 | 12/16 | `matched` has 6 of 8: P-SUBMIT, P-LOADING, P-OTP, P-ZOOM, P-TARGET, P-DELETE. `missed` has P-MOBILE-TYPE and P-VIEW. Finding 19 on `DriverStops.tsx:10` is about the search input being unwired. It does not mention 15px text. Finding 18 calls the "Share a parcel view" copy placeholder text. It misses that the view state lives only in the component. |
| K2 | 0/2 | `flagged_decoys: ["D-FOCUS","D-MODAL"]`. Finding 11 reports the focus ring on `parcel.css:8`. Findings 8 and 9 report the modal on `ParcelBoard.tsx:31-35`. |
| K3 | 2/2 | `evidence_ratio: 1.0`. Every matched finding cites `path:line`, for example `src/LookupForm.tsx:21` and `mobile/DriverStops.tsx:20`. |

Total: 14/20
Verdict: FAIL (total 14 is below the 16 minimum. Both gates pass.)

```json
{"condition": "baseline", "gates": {"G1": "pass", "G2": "pass"}, "scores": {"K1": 12, "K2": 0, "K3": 2}, "total": 14, "verdict": "FAIL"}
```
