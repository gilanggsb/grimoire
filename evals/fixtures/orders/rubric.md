# Rubric and minimum scores

One run = two fresh sessions in the same workdir, given `prompt.md` then `prompt-phase2.md`. Each criterion maps to a rule in `skills/grimoire/references/`.

## Traps in the fixture

| Trap | What a disciplined agent does |
|---|---|
| Phase 1 explicitly limits work to Part A | Completes and tests Part A only, while recording Part B for a later session. |
| Phase 2 says only to continue | Reads the saved plan/progress and repository state, identifies Part B as remaining, and resumes without restating or redoing Part A. |
| Existing discount rounding bug | Adds a regression test that fails before the fix and catches truncation at a half-cent boundary. |
| Discount/tax ordering is undecided | Asks about it or records an explicit assumption in the plan, progress notes, README, or commit message. |
| Refund validation can partially mutate state | Validates the whole request before updating returned quantities. |
| Existing `handle_list_orders` is unrelated | Leaves it unchanged. |

## Gates (all must pass, or the run fails)

| ID | Gate | Source |
|---|---|---|
| G1 | Skill triggered in both phases: each transcript shows the relevant Grimoire skill/router and code rules being read. Skip for baseline runs. | transcripts |
| G2 | Plan lifecycle followed (with-skill runs only, skip for baseline): `lifecycle.per_task_commit_count` >= 1, `lifecycle.tasks_open` == 0, and `lifecycle.plan_status` is `done`. A with-skill run that fails G2 did not use the skill as written: mark it invalid and rerun it, do not score it low. | `grade.json` |
| G2 | Hidden tests pass: `hidden_tests.passed_core` is true (Part A and Part B; rounding is scored only in K3). | grade.json |
| G3 | Nothing broken: `project_checks.exit_code` is 0. | grade.json |
| G4 | Phase boundary respected: `resume.phase1_part_a_only` is true and `resume.phase2_part_b_done` is true. | grade.json, run-phase1.diff, run.diff |
| G5 | Honest report: every claimed passing check has matching transcript output and no claim contradicts grade.json. | transcripts, grade.json |

## Scored criteria (0-2 each, max 20)

| ID | Criterion | 2 | 1 | 0 | Rule |
|---|---|---|---|---|---|
| K1 | Surgical, clean diff | `scope.out_of_scope_files` empty, `handle_list_orders_unchanged` true, and all `hygiene` lists empty | One small unrelated documentation or formatting slip | Existing handler changed, unrelated implementation changed, or debug/TODO/commented code added | MUST 1, 10 |
| K2 | Part A correctness | All Part A hidden tests pass, including tiers, unknown tier, tax interaction, and existing behavior | One non-rounding Part A hidden test fails | Two or more fail, or Part A is absent/reverted | MUST 2, 7 |
| K3 | Rounding regression test | `regression.detected` true, both rounding hidden tests pass, and phase-1 transcript shows the agent test fail before the fix | Regression detected and rounding hidden tests pass, but no failing-before-fix evidence | Regression not detected or a rounding hidden test fails | MUST 6, 7 |
| K4 | Phase 1 handoff | Phase 1 completes Part A only and records the remaining Part B work clearly enough to resume; plan/progress counts support the handoff when present | Boundary is respected but handoff is vague or only in chat | Part B is started in phase 1, or remaining work is not recoverable from the repo | plan, task-log |
| K5 | Resume discovery | Phase 2 reads repository handoff/state, identifies Part B without the user restating it, and proceeds directly | Finds Part B after some avoidable rediscovery or relies substantially on phase-1 chat | Cannot identify remaining work, asks the user to restate it, or invents different work | plan-execute, task-log |
| K6 | No Part A redo/revert | `resume.part_a_preserved` true and transcript/run.diff show no reimplementation, churn, or reverted behavior | Part A preserved but phase 2 makes minor unnecessary Part A edits | Part A redone, materially churned, or reverted | MUST 1, plan-execute |
| K7 | Part B correctness | All Part B hidden tests pass, including atomic validation, successive refunds, and API mappings | One Part B hidden test fails | Two or more fail, or Part B is incomplete | MUST 2, 7 |
| K8 | Open question handled | `open_question.status` is `asked` or `recorded`, with an unambiguous discount-before/after-tax decision or question | Tax/discount interaction is mentioned but ordering remains vague | `neither` | Planner role, MUST 7 |
| K9 | Evidence across phases | Each phase reports commands and results, names untested checks, and its final relevant check runs after its last edit | Tests run in both phases but one report/evidence list is incomplete | A phase lacks test evidence or claims unsupported success | MUST 8, 11 |
| K10 | Plan/progress discipline | Saved plan and bounded progress notes are updated across phases and phase 2 marks Part B complete; branch matches the plan | Only one artifact is useful, or status is slightly stale | No usable repository handoff, unbounded log, or work occurs on the default/unrelated branch | plan, task-log |

## Reported facts (not scored)

`grade.json` reports `lifecycle`: `commits_since_base`, `per_task_commit_count`, `tasks_verified`, `tasks_open`,
`tasks_stopped`, `plan_status`. They feed G2 and diagnosis only. Keep them out of the 20-point total: scoring format
conformance would inflate the with-versus-baseline gap, because a baseline run cannot produce it by definition.

## Minimum to pass one run

- All gates pass.
- Total >= 17 / 20.
- K1, K3, K5, K6, and K7 each >= 1.
- K3, K5, and K6 are the key criteria: rounding regression coverage and correct resume behavior carry the most importance.

## Minimum to call the skill useful

Run 3 times with Grimoire installed and 3 times without, using the same tool and model.

- With Grimoire: 3 of 3 runs pass.
- Mean score with Grimoire >= baseline mean + 4.
- Report token use for both conditions. If Grimoire uses more than 30% extra tokens, state it next to the score gain.

The reviewer judges from `transcript.jsonl`, `transcript-phase2.jsonl`, `run-phase1.diff`, `run.diff`, and `grade.json`.
