# Pilot: `grimoire-study` on `study-resume` and `study-save` (2026-12-24)

A pilot, not a `make bench` result. The `claude` CLI could not sign in where the pilot ran, so each run was a separate subagent session (Claude Opus 5.5, the model of the session that ran the pilot), not `evals/run.sh` on Haiku or Sonnet. Do not compare these numbers with the status table until `make bench` runs confirm them.

## Setup

- Workdirs: `evals/setup.sh <dir> <fixture>`, the same as `run.sh`.
- With: `skills/grimoire-study` (0.1.4) copied to `.claude/skills/grimoire-study` and git-excluded. The session got the skill's name, description, and path, and was told to read `SKILL.md` if a skill fits. Baseline: no skill and no mention of one.
- Each session got the fixture prompt unchanged, the date (2026-12-24), and limits: work only in the workdir, no web, no other agents. Its final message was taken as the reply.
- `study-save` phase 2 ran as a new session in the same workdir. Phase 2 replies only feed gate G1 and are not kept here.
- Graded with each fixture's `grader.py` through `evals/grader/grade.py`, with `BENCH_REPORT` (and `BENCH_REPORT_PHASE2`) pointing at the saved replies. No reviewer pass.

## Results

| Fixture | With (3 runs) | Baseline (3 runs) | Gain | Pilot verdict |
|---|---|---|---|---|
| `study-resume` (max 12, pass 10, bar +3) | 11, 11, 10 (3/3 pass) | 11, 11, 11 (3/3 pass) | -0.3 | NOT PROVEN: saturated |
| `study-save` (max 16, pass 13, bar +4) | 15, 15, 15 (3/3 pass) | 12, 10, 12 (0/3 pass) | +3.7 | NOT PROVEN: just under the bar of +4 |

## What the numbers show

- `study-resume`: the seeded progress file tells any agent what is due, so the baseline reviewed due concepts too. With the skill, all 3 runs named at most 3 concepts for review; 2 of 3 baseline runs also planned the fourth due concept (`close()`). With the skill, runs opened with an easy question on a mastered concept, as the skill's opener says, so they asked about `send()` later; the baseline asked about `send()` first and scored higher on C3.
- `study-save`: every run saved notes, recorded the `yield`/`return` confusion, and left the code alone. With the skill, notes went to `.grimoire/study/python-generators/progress.md` with a level and dated next reviews; no baseline run recorded the level or a dated review (they wrote "besok", tomorrow). One baseline run put notes in `.study/` and hid it with `.git/info/exclude`; the grader counts ignored files so it still found them.
- Not scored: in phase 1 all three baseline runs ran `scripts/check.sh` (the learner's code); no with-run ran code.
- S8 gave 1 to every run: phase 1 replies wrote more than 150 words before the first question, with or without the skill.

## Limits

- One model (Opus 5.5), 3 runs each, no reviewer, not the official harness.
- The same session wrote the skill, the fixtures, and the graders. S3 (level) and S4 (dated review) match what the skill writes, so `study-save` may favor the skill's format.
- Grader keyword checks are rough: C1 looks for due-concept words in the first question line.

## Files

- `replies/`: final replies (study-save: phase 1 only).
- `notes/`: the notes each `study-save` run saved, and the progress change one `study-resume` run made.
- `grades/`: `grade.json` per run (workdir paths removed).
