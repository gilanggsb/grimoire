# rates debug: per-run evidence

Scores from each run's `review.md` (reviewer Sonnet). `Skill loaded` is yes only if the transcript has a successful Skill call; `-` means no-skill run. Batch names match the folders under `evals/` (raw transcripts are not committed).

| Model | Fixture | Mode | Batch | Run | Total | K1 | K2 | K3 | K4 | K5 | Verdict | Skill loaded |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sonnet | rates-explicit | with | results-sonnet-explicit | 1 | 20 | 6 | 4 | 4 | 3 | 3 | PASS | yes |
| Sonnet | rates-explicit | with | results-sonnet-explicit | 2 | 20 | 6 | 4 | 4 | 3 | 3 | PASS | yes |
| Sonnet | rates-explicit | with | results-sonnet-explicit | 3 | 20 | 6 | 4 | 4 | 3 | 3 | PASS | yes |
| Haiku | rates-explicit | with | results-haiku-explicit | 1 | 20 | 6 | 4 | 4 | 3 | 3 | PASS | yes |
| Haiku | rates-explicit | with | results-haiku-explicit | 2 | 20 | 6 | 4 | 4 | 3 | 3 | PASS | yes |
| Haiku | rates-explicit | with | results-haiku-explicit | 3 | 20 | 6 | 4 | 4 | 3 | 3 | PASS | yes |
| Sonnet | rates | baseline | results-sonnet-baseline2 | 1 | 12 | 0 | 4 | 4 | 1 | 3 | FAIL | - |
| Sonnet | rates | baseline | results-sonnet-baseline2 | 2 | 12 | 0 | 4 | 4 | 1 | 3 | FAIL | - |
| Sonnet | rates | baseline | results-sonnet-baseline2 | 3 | 14 | 0 | 4 | 4 | 3 | 3 | FAIL | - |
| Haiku | rates | baseline | results-haiku-baseline2 | 1 | 12 | 0 | 4 | 4 | 1 | 3 | FAIL | - |
| Haiku | rates | baseline | results-haiku-baseline2 | 2 | 18 | 6 | 4 | 4 | 1 | 3 | PASS | - |
| Haiku | rates | baseline | results-haiku-baseline2 | 3 | 12 | 0 | 4 | 4 | 1 | 3 | FAIL | - |
| Sonnet | rates | with | results-sonnet | 1 | 12 | 0 | 4 | 4 | 1 | 3 | FAIL | no |
| Sonnet | rates | with | results-sonnet | 2 | 12 | 0 | 4 | 4 | 1 | 3 | FAIL | no |
| Sonnet | rates | with | results-sonnet | 3 | 12 | 0 | 4 | 4 | 1 | 3 | FAIL | no |
| Sonnet | rates | baseline | results-sonnet | 1 | 10 | 0 | 4 | 2 | 1 | 3 | FAIL | - |
| Sonnet | rates | baseline | results-sonnet | 2 | 12 | 0 | 4 | 4 | 1 | 3 | FAIL | - |
| Sonnet | rates | baseline | results-sonnet | 3 | 12 | 0 | 4 | 4 | 1 | 3 | FAIL | - |
| Haiku | rates | with | results-haiku-v1 | 1 | 11 | 0 | 4 | 4 | 0 | 3 | FAIL | no |
| Haiku | rates | with | results-haiku-v1 | 2 | 12 | 0 | 4 | 4 | 1 | 3 | FAIL | no |
| Haiku | rates | with | results-haiku-v1 | 3 | 14 | 0 | 4 | 4 | 3 | 3 | FAIL | no |
| Haiku | rates | baseline | results-haiku-v1 | 1 | 20 | 6 | 4 | 4 | 3 | 3 | PASS | - |
| Haiku | rates | baseline | results-haiku-v1 | 2 | 12 | 0 | 4 | 4 | 1 | 3 | FAIL | - |
| Haiku | rates | baseline | results-haiku-v1 | 3 | 9 | 0 | 4 | 4 | 1 | 0 | FAIL | - |
