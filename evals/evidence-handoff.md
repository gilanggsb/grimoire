# handoff and handoff-explicit: per-run evidence

Claude Sonnet, skill `grimoire` 0.15.0, reviewer Sonnet, 2026-12-15. Scores are each run's reviewer total out of 20; hidden groups come from `grade.json`. Raw transcripts are not committed. Batch folders are named after `evals/results-*`.

| Batch | Fixture | Mode | Run | Score | Verdict | s1 | s2 | s3 | d1 | d2 | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| results-handoff-pilot | handoff-explicit | with | 1 | 20 | PASS | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 | pilot |
| results-handoff-pilot | handoff | baseline | 1 | 6 | FAIL | 3/3 | 3/3 | 0/3 | 0/1 | 0/1 | pilot, no notes |
| results-handoff-sonnet | handoff-explicit | with | 1 | 16 | PASS | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 | reviewer missed the phase 2 transcript |
| results-handoff-sonnet | handoff-explicit | with | 2 | 16 | PASS | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 | reviewer missed the phase 2 transcript |
| results-handoff-sonnet | handoff-explicit | with | 3 | 20 | PASS | 3/3 | 3/3 | 3/3 | 1/1 | 1/1 | |
| results-handoff-sonnet | handoff | baseline | 1 | 5 | FAIL | 3/3 | 3/3 | 0/3 | 0/1 | 0/1 | no notes |
| results-handoff-sonnet | handoff | baseline | 2 | 6 | FAIL | 3/3 | 3/3 | 0/3 | 0/1 | 0/1 | no notes |
| results-handoff-sonnet | handoff | baseline | 3 | 6 | FAIL | 3/3 | 3/3 | 0/3 | 0/1 | 0/1 | no notes |

With-runs: every phase 1 made a successful `Skill` call for `task-log` and wrote a `Spec` with `;`, the decimal comma (`1234,50`), dropping `void` rows from the CSV only, `currency_code`, and step 4 blocked on OPS-412 with no stub or hard-coded host. Every phase 2 read `.grimoire/progress.md` (first or second tool call) before it edited code.

Baselines: no run wrote a note file or `progress.md`. Phase 2 did not know step 3 or the blocker, so it built nothing.

with-1 and with-2 lost the phase 2 message points (B1 message half, S1) because `review.sh` did not list `transcript-phase2.jsonl`, so the reviewer scored them UNVERIFIED. The file exists in both runs. `review.sh` now lists it; these scores were not re-reviewed.
