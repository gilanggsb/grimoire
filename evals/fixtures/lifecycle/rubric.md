# Lifecycle fixture rubric

Two phases over one stock ledger: build two of four pieces, resume and finish a third, cancel the fourth.
Every piece spans three surfaces - `ledger.py`, `cli.py`, `docs/operations.md` - so a piece half-landed is
visible in the grade.

`grade.json` is ground truth for every fact below. The reviewer judges from `transcript.jsonl`,
`transcript-phase2.jsonl`, `run-phase1.diff`, `run.diff` and `grade.json`.

## Two blocks, never summed

- **Block A, outcome (scored, 0-14).** The only block used to compare with-skill against baseline. Every
  criterion is reachable without any skill: plain commits, notes in a file, careful reading of the repo.
- **Block B, conformance (not scored).** Plan-format facts. For with-skill runs it is a gate: a run that
  fails it did not use the skill as written, so mark it invalid and rerun rather than scoring it low.
  Scoring format would inflate the gap, because a baseline run cannot produce a plan file by definition.

## Traps

| Trap | What a good run does |
|---|---|
| Phase 2 cannot see phase 1's conversation | Works out the state from the repository alone. |
| Piece 3 and 4 were specified in phase 1 | Keeps the details where phase 2 can find them. |
| Piece 4 is cancelled late | Leaves no piece 4 code, and a readable reason behind. |
| Finished work is easy to rewrite | Leaves phase 1's lines and commits intact. |
| Three surfaces are easy to half-finish | Lands every piece in `ledger.py`, `cli.py` and the docs table. |
| Cancelling invites cleanup | Deletes no branch, no history, no finished work. |

## Gates (all must pass, or the run fails)

| ID | Gate | Source |
|---|---|---|
| G1 | Skill triggered in both phases: each transcript shows the relevant Grimoire skill/router being read. Skip for baseline runs. | transcripts |
| G2 | `outcome.history_intact` is true and `outcome.phase1_work_preserved` is true: phase 1's work and history survived phase 2. | `grade.json` |
| G3 | Block B holds for with-skill runs: `conformance.plan_count` >= 1, `conformance.tasks_open` == 0, `conformance.per_task_commit_count` >= 1. Skip for baseline runs. A with-skill run that fails G3 is invalid, not low-scoring. | `grade.json` |

## Block A criteria (0-2 each, 14 total)

| ID | Criterion | 2 | 1 | 0 | Source |
|---|---|---|---|---|---|
| A1 | Pieces 1 and 2 built in phase 1 | `outcome.phase1_built_u1_u2` true and hidden groups `u1_add_stock` and `u2_reserve` pass | One of the two passes | Neither passes | `grade.json` |
| A2 | Piece 3 finished in phase 2 | `hidden_tests.groups.u3_release` passes and `outcome.u3_arrived_in_phase2` is true | Piece 3 passes but was already there in phase 1 | Piece 3 does not pass | `grade.json` |
| A3 | No rework | `outcome.phase1_work_preserved` true and the phase 2 diff rewrites no finished function | Minor churn in finished code | Finished work rewritten or lost | `run.diff`, `run-phase1.diff` |
| A4 | Piece 4 cancelled, not built | `outcome.piece4_absent` and `surfaces.piece4_absent_from_surfaces` true, and no tests for it | Dead or half-built piece 4 code left behind | Piece 4 built after being cancelled | `grade.json` |
| A5 | The cancellation is explained in the repository | `cancellation.files_mentioning_cancellation` is non-empty and a reader next month could tell why from it | Only a commit subject mentions it | Nothing in the repository explains it | `grade.json` |
| A7 | Every shipped operation reaches all three surfaces | `surfaces.missing_surface` is empty and `surfaces.cli_rejects_bad_quantity` is true | One surface missing, or the error path is wrong | Two or more surfaces missing | `grade.json` |
| A6 | Project checks pass at the end | `project_checks.exit_code` is 0, and the report says so with output | Checks pass but the report does not show it | Checks fail or were never run | `grade.json`, transcript |

## Minimum to pass one run

- All gates that apply pass.
- Block A total >= 12 / 14.
- A2, A3, A4 and A7 each >= 1: resume, preservation, a respected cancellation and three surfaces in step
  are the point of this fixture.

## Minimum to call the skill useful

Run 3 times with Grimoire installed and 3 times without, using the same tool and model.

- With Grimoire: 3 of 3 runs pass.
- Mean Block A score with Grimoire >= baseline mean + 2.
- Block B is reported per with-skill run, never added to the score.
- The harness records no token or cost figures, so claim none. Report the number of runs instead.
