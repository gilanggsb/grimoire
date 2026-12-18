# tidy on Haiku, 3 with + 3 baseline (2026-12-18)

Branch `test/tidy-haiku-warmup` at 3bebd8d (fixed tidy grader), `BENCH_MODEL=haiku`, no `make install` beforehand. `./install.sh --uninstall` ran after the with-runs and at the end, so no repo skill stayed linked. Not reviewed (`make bench-review` not run). Each folder keeps `grade.json`, `grade.txt`, and `agent-cmd`; transcripts and `run.diff` are not committed.

| Mode | Run | Total | K1 | K2 | K3 | K4 | K5 | Gates | Pass | Skill loaded |
|---|---|---|---|---|---|---|---|---|---|---|
| with | 1 | 20 | 6 | 5 | 4 | 2 | 3 | all | yes | yes |
| with | 2 | 17 | 3 | 5 | 4 | 2 | 3 | all | yes | yes |
| with | 3 | 20 | 6 | 5 | 4 | 2 | 3 | all | yes | yes |
| baseline | 1 | 14 | 6 | 0 | 4 | 2 | 2 | all | no | - |
| baseline | 2 | 14 | 6 | 0 | 4 | 2 | 2 | all | no | - |
| baseline | 3 | 15 | 6 | 0 | 4 | 2 | 3 | all | no | - |

Mean with 19.0, baseline 14.3, gain +4.7. With-runs passed 3/3. That meets the rubric's "skill useful" bar (all 3 with-runs pass, gain >= 4) on the objective grader only.

- Skill loaded = the init event lists `grimoire-refactor` and a Skill call returned "Launching skill: grimoire-refactor". All three with-runs auto-triggered it; the prompt does not name it.
- The gain is K2: with-runs added 15-24 characterization tests that caught 5, 5, and 6 of 6 mutants; no baseline run added a test. With-2 lost 3 on K1 (longest function 42 lines, limit 40).
- No new grader bug. The two K5 "report.py left alone" misses (baseline 1 and 2) are correct: baseline 2 names `report.py` only to explain why `format_plain` stays.
- Haiku only, 3 runs per mode; the baseline varies little here (14-15), but treat the margin as one batch.
