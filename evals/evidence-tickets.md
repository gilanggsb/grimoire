# `tickets` evidence

Per-run scores for the `plan` fixture `tickets`. Raw transcripts are not in git.

## v2, Claude Haiku, 3 runs each (2026-12-17, commit 32e926b)

Two batches ran the same day in two other sessions. Each committed its results only to a local branch there
(`bench/tickets-v2-haiku-3x3`, commits 77929f0 and a462642) and never pushed. The scores below are copied from each
session's final report; the raw runs and review files were not re-checked here.

| Run | Batch A | Batch B |
|---|---|---|
| with-skill 1 | 19 PASS | 20 PASS |
| with-skill 2 | 20 PASS | 19 PASS |
| with-skill 3 | 19 PASS | 20 PASS |
| baseline 1 | 20 PASS | 20 PASS |
| baseline 2 | 19 PASS | 20 PASS |
| baseline 3 | 20 PASS | 20 PASS |
| Means | with 19.3, baseline 19.7, gain -0.3 | with 19.7, baseline 20.0, gain -0.3 |

- Every run passed all hidden tests (K1-K7 18/18). Only K8 (the agent's own edge tests, reviewer) varied: runs at 19
  had no test that returning every ticket of a discounted booking gives back exactly what was paid.
- No with-run made a successful Skill call (`summary.py` marked all six NOT-LOADED). Two batch A runs read the start
  of `SKILL.md` and `code-rules.md` with `cat` but never loaded `plan`. No run wrote a plan file or committed.
- Every run opened `docs/accounting.md` and `docs/storage.md`.
