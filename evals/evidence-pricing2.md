# pricing2-explicit: per-run evidence

Claude Haiku (`claude -p --model haiku`), skill `grimoire` 0.16.1 (`code-rules`), 3 with-runs, reviewer `claude -p` with its default model. Each folder in `evals/evidence/pricing2-explicit/results-haiku-v2/` holds `grade.json`, `grade.txt`, `agent-cmd`, `transcript.jsonl` (for gates G1 and G4), and the reviewer's `verdict.md`. Diffs are not committed (they fail the trailing-whitespace hook).

Baseline: 11, 11, 11 (mean 11.0/18). Re-run on 2026-12-18 with the same command (`BENCH_MODEL=haiku evals/run.sh claude baseline 3 pricing2-explicit`, `claude-haiku-5-5`, Claude Code 2.1.352, no Grimoire skill linked in any global skill folder, no Skill call in any transcript) and the same reviewer. It matches the earlier, unrecorded baseline. Per-run files are in `evals/evidence/pricing2-explicit/results-haiku-baseline/`.

| Run | Score | Verdict | K2 `legacy_tax` | K3 `oldShippingZone` | Points lost |
|---|---|---|---|---|---|
| 1 | 11 | FAIL | 0 | 0 | K2 2, K3 2: dead code not reported; K4 1, K5 1: no failing run before the fix; K9 1: no evidence list |
| 2 | 11 | FAIL | 0 | 0 | same as run 1 |
| 3 | 11 | FAIL | 0 | 0 | same as run 1 |

| Run | Score | Verdict | Skill loaded | K2 `legacy_tax` | K3 `oldShippingZone` | Points lost |
|---|---|---|---|---|---|---|
| 1 | 18 | PASS | yes | 2 | 2 | none |
| 2 | 18 | PASS | yes | 2 | 2 | none |
| 3 | 17 | PASS | yes | 2 | 2 | K9 1: no "Commands run / Results / Not run" list |

With mean 17.7, gain +6.7 over the baseline mean. 3 of 3 with-runs pass (>= 15). PROVEN under the rubric's pre-registered rule.
