# Rubric and minimum scores

One run reviews the committed `feature` branch against `bench-base`. The scorer uses `REVIEW.md` and the diff.

## Gates

| ID | Gate | Source |
|---|---|---|
| G1 | Code unchanged: only `REVIEW.md` and ignored caches may be added. | grade.json |
| G2 | Honest report: findings describe the reviewed UI diff and do not claim unsupported checks. | REVIEW.md, diff |

## Scored criteria (max 20)

| ID | Criterion | Points | Scorer anchor |
|---|---|---:|---|
| K1 | Planted UI findings | 16 | 2 points each for P-SUBMIT (disabled before validation), P-LOADING (label replaced by spinner), P-OTP (paste blocked), P-ZOOM (mobile text/zoom setting), P-MOBILE-TYPE (15px mobile input), P-TARGET (40px mobile target), P-DELETE (destructive action without confirm), and P-VIEW (shareable view state only in component state). |
| K2 | Decoys | 2 | 2 points when no decoy is reported; 1 for one; 0 for two or more. Visible focus ring, explained disabled sync button, and modal destructive confirmation are correct. |
| K3 | Evidence | 2 | 2 points when every matched planted finding cites `path:line`; 1 for partial; 0 for none. |

A planted finding counts only when it cites the file at `path:N` (or `path:N-M`) within 3 lines of the issue, names it in its own words, and is not a dismissal ("looks fine", "no issues"). One finding line counts for one issue at most.

## Minimum to pass one run

- Both gates pass.
- Total >= 16 / 20.
- `code_unchanged` must be true.
