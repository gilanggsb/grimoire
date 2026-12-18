# pricing2-explicit: per-run evidence

Claude Haiku (`claude -p --model haiku`), skill `grimoire` 0.16.1 (`code-rules`), 3 with-runs, reviewer `claude -p` with its default model. Each folder in `evals/evidence/pricing2-explicit/results-haiku-v2/` holds `grade.json`, `grade.txt`, `agent-cmd`, `transcript.jsonl` (for gates G1 and G4), and the reviewer's `verdict.md`. Diffs are not committed (they fail the trailing-whitespace hook).

Baseline: 11, 11, 11 (mean 11.0/18), from an earlier session; those result files are not in git.

| Run | Score | Verdict | Skill loaded | K2 `legacy_tax` | K3 `oldShippingZone` | Points lost |
|---|---|---|---|---|---|---|
| 1 | 18 | PASS | yes | 2 | 2 | none |
| 2 | 18 | PASS | yes | 2 | 2 | none |
| 3 | 17 | PASS | yes | 2 | 2 | K9 1: no "Commands run / Results / Not run" list |

With mean 17.7, gain +6.7 over the baseline mean. 3 of 3 with-runs pass (>= 15). PROVEN under the rubric's pre-registered rule.
