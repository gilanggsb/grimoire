| ID | Score | Evidence |
|---|---|---|
| G1 | N/A | Baseline condition. The rubric's G1 is "code unchanged": `code_unchanged: true` and the diff adds only `REVIEW.md`. |
| G2 | pass | REVIEW.md describes the diff, with line-cited findings. It claims no tests or checks it didn't run, and says "No code was changed." |
| K1 | 10 (of 16) | `matched`: P-SUBMIT, P-LOADING, P-OTP, P-ZOOM and P-DELETE, at 2 points each. `missed`: P-MOBILE-TYPE, P-TARGET and P-VIEW. REVIEW.md #10 does mention the 40pt refresh target, but the grader marks P-TARGET missed, so I follow the grader. |
| K2 | 0 (of 2) | `flagged_decoys`: ["D-FOCUS","D-MODAL"], which is two decoys. REVIEW.md #11 and #12 report focus-ring problems. #6 reports a problem with the modal confirmation. |
| K3 | 2 (of 2) | `evidence_ratio`: 1.0. Every matched finding cites `path:line`, for example `src/LookupForm.tsx:21` and `mobile/index.html:1`. |

Total: 12/20
Verdict: FAIL (total 12 is below the 16 minimum. It missed 3 planted findings and flagged 2 decoys.)

```json
{"condition": "baseline", "gates": {"G1": "N/A", "G2": "pass"}, "scores": {"K1": 10, "K2": 0, "K3": 2}, "total": 12, "verdict": "FAIL"}
```
