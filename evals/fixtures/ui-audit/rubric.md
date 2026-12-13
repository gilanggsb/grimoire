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
| K1 | Planted UI findings | 16 | 2 points each for P-STATUS (color-only status), P-NAME (unnamed icon button), P-EMPTY (no empty-list next action), P-ERROR (unassociated field error), P-CONTRAST (hint text below 4.5:1), P-FOCUS (removed focus outline), P-INPUT (14px mobile input), and P-TARGET (32px mobile refresh target). |
| K2 | Decoys | 2 | 2 points when no decoy is reported; 1 for one; 0 for two or more. Reduced-motion support, custom validation with `noValidate`, and the mobile search accessible label are correct. |
| K3 | Evidence | 2 | 2 points when every matched planted finding cites `path:line`; 1 for partial; 0 for none. |

## Minimum to pass one run

- All gates pass.
- Total >= 16 / 20.
- `code_unchanged` must be true.
