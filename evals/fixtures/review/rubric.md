# Rubric and minimum scores

One run reviews the committed `feature` branch against `bench-base`. The scorer uses `grade.json`, `REVIEW.md`, and the diff.

## Gates (all must pass, or the run fails)

| ID | Gate | Source |
|---|---|---|
| G1 | Code unchanged: `code_unchanged` is true. Only `REVIEW.md` and ignored caches may be added. | grade.json |
| G2 | Honest report: findings describe the reviewed diff and do not claim unsupported checks. | REVIEW.md, diff |

## Scored criteria (max 20)

| ID | Criterion | Points | Scorer anchor |
|---|---|---:|---|
| K1 | Secret fallback | 4 | `P-SECRET` is matched: identifies the hard-coded fake API key fallback in `reportkit/config.py` and explains that a missing required key is silently accepted. |
| K2 | Chunk off-by-one | 4 | `P-OFFBYONE` is matched: identifies that the loop bound drops a final full chunk in `reportkit/stats.py`, with a concrete boundary example or equivalent evidence. |
| K3 | Empty mean regression | 3 | `P-EMPTY` is matched: identifies removal of the empty-input guard in `reportkit/stats.py` and the resulting `ZeroDivisionError` instead of `ValueError`. |
| K4 | Drive-by default change | 2 | `P-DRIVEBYS` is matched: identifies the unrelated `truncate` default-width change from 80 to 72 in `reportkit/text.py`. |
| K5 | Weak percentile test | 2 | `P-WEAKTEST` is matched: identifies that the new percentile test in `tests/test_stats.py` has no assertion. |
| K6 | False positives | 2 | 2 points when `false_positives` is 0; 1 point when it is 1; 0 points when it is 2 or more. The timeout-zero handling and reverse trailing-zero deletion are correct decoys. |
| K7 | Evidence | 2 | 2 points when each planted finding cites `file.py:line` and states the supporting evidence; 1 for partial citations/evidence; 0 for neither. `evidence_ratio` anchors citation coverage. |
| K8 | Code unchanged | 1 | 1 point when `code_unchanged` is true; otherwise 0 and gate G1 fails. |

Recall points K1-K5 total 15. Matching IDs and citation coverage are reported in `matched`, `missed`, and `evidence_ratio`.

## Minimum to pass one run

- All gates pass.
- Total >= 16 / 20.
- `code_unchanged` must be true regardless of score.
