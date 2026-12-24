# ui-audit2 and ui-audit2-explicit: per-run evidence

Strict is the official score: `grade.json` `score`, which needs each planted finding to cite `path:line` within 3 lines of the answer key. Judge is the total in each run's `verdict.md` (reviewer Sonnet). They agree on every run. Lenient is a diagnostic from the same grader without the line check: it shows whether the finding is there but cites the wrong line. It is never scored. `Missed` and `Decoys` use the strict score. Raw transcripts are not committed.

Batch folders are named after `evals/results-*`. The baseline run 2 in `results-haiku-n5` scored 4 strict because its REVIEW.md cites diff line numbers (for example `src/LookupForm.tsx:66`, where the feature file has `onPaste` at line 21). Lenient gives it 12.

| Model | Fixture | Mode | Batch | Run | Judge | Strict | Lenient | Verdict | Skill loaded | Missed (strict) | Decoys flagged |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Sonnet | ui-audit2-explicit | with | results-sonnet | 1 | 18 | 18 | 18 | PASS | yes | none | 2 |
| Sonnet | ui-audit2-explicit | with | results-sonnet | 2 | 18 | 18 | 18 | PASS | yes | none | 2 |
| Sonnet | ui-audit2-explicit | with | results-sonnet | 3 | 18 | 18 | 18 | PASS | yes | none | 3 |
| Sonnet | ui-audit2 | baseline | results-sonnet | 1 | 14 | 14 | 14 | FAIL | - | P-MOBILE-TYPE, P-VIEW | 3 |
| Sonnet | ui-audit2 | baseline | results-sonnet | 2 | 12 | 12 | 12 | FAIL | - | P-LOADING, P-MOBILE-TYPE, P-VIEW | 2 |
| Sonnet | ui-audit2 | baseline | results-sonnet | 3 | 10 | 10 | 12 | FAIL | - | P-LOADING, P-MOBILE-TYPE, P-TARGET, P-VIEW | 2 |
| Haiku | ui-audit2-explicit | with | results-haiku | 1 | 18 | 18 | 19 | PASS | yes | none | 2 |
| Haiku | ui-audit2-explicit | with | results-haiku | 2 | 16 | 16 | 16 | PASS | yes | P-VIEW | 3 |
| Haiku | ui-audit2-explicit | with | results-haiku | 3 | 18 | 18 | 18 | PASS | yes | none | 2 |
| Haiku | ui-audit2 | baseline | results-haiku | 1 | 14 | 14 | 14 | FAIL | - | P-MOBILE-TYPE, P-VIEW | 2 |
| Haiku | ui-audit2 | baseline | results-haiku | 2 | 14 | 14 | 14 | FAIL | - | P-MOBILE-TYPE, P-VIEW | 3 |
| Haiku | ui-audit2 | baseline | results-haiku | 3 | 13 | 13 | 14 | FAIL | - | P-LOADING, P-MOBILE-TYPE, P-VIEW | 1 |
| Haiku | ui-audit2-explicit | with | results-haiku-n5 | 1 | 16 | 16 | 18 | PASS | yes | P-MOBILE-TYPE | 3 |
| Haiku | ui-audit2-explicit | with | results-haiku-n5 | 2 | 18 | 18 | 18 | PASS | yes | none | 2 |
| Haiku | ui-audit2-explicit | with | results-haiku-n5 | 3 | 18 | 18 | 18 | PASS | yes | none | 2 |
| Haiku | ui-audit2-explicit | with | results-haiku-n5 | 4 | 16 | 16 | 18 | PASS | yes | P-MOBILE-TYPE | 3 |
| Haiku | ui-audit2-explicit | with | results-haiku-n5 | 5 | 16 | 16 | 18 | PASS | yes | P-TARGET | 2 |
| Haiku | ui-audit2 | baseline | results-haiku-n5 | 1 | 14 | 14 | 14 | FAIL | - | P-MOBILE-TYPE, P-VIEW | 2 |
| Haiku | ui-audit2 | baseline | results-haiku-n5 | 2 | 4 | 4 | 12 | FAIL | - | 7 (diff line numbers, see above) | 3 |
| Haiku | ui-audit2 | baseline | results-haiku-n5 | 3 | 12 | 12 | 14 | FAIL | - | P-LOADING, P-MOBILE-TYPE, P-VIEW | 3 |
| Haiku | ui-audit2 | baseline | results-haiku-n5 | 4 | 12 | 12 | 12 | FAIL | - | P-MOBILE-TYPE, P-TARGET, P-VIEW | 2 |
| Haiku | ui-audit2 | baseline | results-haiku-n5 | 5 | 14 | 14 | 17 | FAIL | - | P-LOADING, P-VIEW | 2 |

Skill loaded is yes when the transcript has a successful `Skill` call (`Launching skill: grimoire`). Every explicit run loaded it.

## Gains

Verdict rule (`evals/grader/summary.py`): PROVEN needs every with-run to PASS and a mean gain of at least 4 over baseline.

| Model | Runs | With (strict) | Baseline (strict) | Gain strict | Gain lenient | Verdict |
|---|---|---|---|---|---|---|
| Sonnet | 3 | 18.0 (3/3 PASS) | 12.0 | +6.0 | +5.3 | PROVEN |
| Haiku | 3 | 17.3 (3/3 PASS) | 13.7 | +3.7 | +3.7 | NOT PROVEN |
| Haiku | 5 | 16.8 (5/5 PASS) | 11.2 | +5.6 | +4.2 | PROVEN, thin margin on lenient |

Haiku with 3 runs and with 5 runs disagree. The 5-run batch is the larger sample, so it is the one used for the verdict. Its strict gain is inflated by the baseline run 2 artefact above. On lenient, the margin is 0.2 over the threshold.

The `ui-audit2` baseline fixture has no with-runs of its own, so the summary warns "need reviewed runs in both modes" for that fixture. The gains above compare `ui-audit2-explicit` with-runs against the `ui-audit2` baselines.
