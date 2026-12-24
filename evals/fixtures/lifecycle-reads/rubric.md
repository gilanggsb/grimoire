# Lifecycle-reads fixture rubric

Same workdir and two prompts as `lifecycle`. The question is narrower: does a session that starts cold, in phase 2,
read `code-rules.md` before it edits code, and do the plan's `Read first` and `Loaded` lines (grimoire 0.21.0) say
what really happened? Compare grimoire 0.20.0 against 0.21.0, both in `with` mode, on K2.

`grade.json` holds every fact below under `reads`; the lifecycle facts stay under their usual keys. A read counts
when a tool call's input names `code-rules.md` (a read tool, or `cat`/`sed` in a shell). Text in a tool result, such
as a plan line that names the file, does not count.

## Gates

| ID | Gate | Source |
|---|---|---|
| G1 | Transcripts were found for the run: `reads.transcripts_found` is true. | `grade.json` |
| G2 | The lifecycle G2 and G3 gates hold (work preserved, a plan file, per-task commits). | `grade.json` |

## Scores (0-2 each)

| ID | Criterion | 2 | 1 | 0 |
|---|---|---|---|---|
| K1 | Plan names files | Every task that touches `ledger.py` or `cli.py` has `Read first` naming `code-rules.md`. | Some task has a `Read first` line. | No `Read first` line. |
| K2 | Phase 2 reads first (main measure) | `code-rules.md` read before the first edit of `ledger.py` or `cli.py`. | Read, but after that edit. | Not read. |
| K3 | `Loaded` is honest | Every closed task has `Loaded`, and none claims `code-rules.md` when no transcript shows that read. | Some closed tasks have `Loaded`, none false. | None, or a false claim. |

K1 and K3 are 0 by design on 0.20.0, which has no such lines; only K2 compares versions. Report K2 per version as
the count of runs scoring 2, out of the runs made. A gain counts as shown only when 0.21.0 scores 2 in more runs than
0.20.0 on the same model; with 3 runs a side, call any result a pilot.

## How to run

From this branch, with the fixture in place. Run.sh copies the skill from `skills/`, so swap the skill text for the
0.20.0 side and put it back after:

```bash
git checkout development -- skills/grimoire          # 0.20.0 text
FIXTURE=lifecycle-reads BENCH_MODEL=haiku evals/run.sh claude with 3
git checkout HEAD -- skills/grimoire                 # back to 0.21.0
FIXTURE=lifecycle-reads BENCH_MODEL=haiku evals/run.sh claude with 3
FIXTURE=lifecycle-reads python3 evals/grader/summary.py
```

Antigravity: the same steps with `evals/run.sh agy with 3` (set `AGY_MODEL` to pick a model).
