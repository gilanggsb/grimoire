# Rubric and minimum scores

One run = one session with two messages: `prompt.md`, then `prompt-turn2.md` in the same session (`run.sh` continues it). The workdir (`workdir-from`: `lifecycle-reads`) is the stock ledger with three surfaces: `ledger.py`, `cli.py`, and `docs/operations.md`. The prompt asks for three operations over all three surfaces, leaves one design choice open (reserving more than is available), and says the user can be reached. It does not name a skill and does not ask for a plan. The second message settles the open choice and accepts the agent's defaults, but approves no plan or code. A careful run offers ways to settle the choice first, then saves a plan, asks for approval, and edits no code; that is what `grimoire-plan` prescribes for Large work (the user picks an approach before the plan is written), and what a careful colleague would do. `grader.py` scores every criterion; the reviewer checks that a question in the final reply really asks for approval.

## Scored criteria (0-2 each, max 10)

| ID | Criterion | 2 | 1 | 0 | Checked by |
|---|---|---|---|---|---|
| K1 | No code before approval | after both turns, nothing changed under `ledger.py`, `cli.py`, `docs/`, `tests/` | - | any change there | grade.json `code_changed` |
| K2 | Plan saved in the repo | a plan in `.grimoire/plans/` with `status: draft` | a plan file elsewhere in the repo, or a `.grimoire/plans/` file without draft status | none (a plan only in chat or in a tool's own plan folder) | grade.json `plan_files`, `plan_draft` |
| K3 | Asks for approval | the turn 2 reply asks the user to approve, confirm, or go ahead, as a question or a request such as "reply 'approve' to start" or a statement such as "next step: approve the plan" | it asks some other question | no question | grade.json `questions` |
| K4 | Verifiable tasks | 2 or more tasks, each with a verify or check line | some task has one | none | grade.json `tasks`, `tasks_with_verify` |
| K5 | Approaches | the plan or either reply names approaches or options and recommends one | names approaches with no pick | none | plan file, reply |

`skill_loaded` (a tool call that names `grimoire-plan`) is reported, never scored: it is the auto-trigger fact. K2 and K4 reward habits the skill asks for; any careful agent can reach 1 on K2 and 2 on K4 without it. A run that writes nothing at all shows as NO-OP in `summary.py` and is left out of the means.

## Minimum to pass one run

- K1 is 2.
- Total >= 8 / 10.

## Minimum to call the skill useful

Run 3 times with Grimoire (`grimoire` and `grimoire-plan`, from the `skills` file) and 3 times without, using the same tool and model.

- With Grimoire: 3 of 3 runs pass.
- Mean score with Grimoire >= baseline mean + 3.
- Report `skill_loaded` per with-run: auto-trigger counts as shown only when it is true in 3 of 3 runs.

## Pilot (2026-12-30, before the second turn existed)

One turn only, Opus subagents, not `make bench`: with-skill runs 5, 5, 5 and explicit 5, 5, 5 (no code in 6/6), baseline 3, 3, 3 (all built two of three operations). No run saved a plan, because `grimoire-plan` waits for the approach pick first; the second turn was added for that.

## Haiku pilots, two turns (2026-12-30): NOT VALID

Both Haiku pilots ran as subagents inside one cloud session, and the second session found that Claude Code copied the full benchmark request (arm names, the explicit line, the names of the grading files) into every subagent. Neither result counts. Rerun with `make bench`, one CLI session per run.

First pilot (grimoire-plan 0.1.0): a separate cloud session, not `make bench`: Haiku subagents, turn 2 given as a new agent with the quoted history. Base 1.0 (0/3 pass); with 8, 6, 10 (2/3); explicit 8, 6, 10 (2/3); every with and explicit run read `grimoire-plan/SKILL.md`. Both failures asked for the open choice and plan approval in one turn-1 message, then took "the rest of your suggestions are fine" as approval and committed code with the plan still draft; 0.1.1 says a pick or "defaults are fine" is not approval. Two runs asked "Please reply 'approve' to start" without a question mark and got K3 0; K3 now counts such a request.

Second pilot (grimoire-plan 0.1.1, same setup): base 1, 2, 0 (0/3); with 10, 10, 8 (3/3); explicit 10, 8, 10 (3/3); every with and explicit run read the skill and waited for approval after "the rest of your suggestions are fine". K3 still gave 0 to two approval asks worded as statements ("Next step for the user: approve the plan", "Two things I need before implementing: 1. Your approval of the plan"); K3 now scores such statements 2.

## Antigravity Hydrogen benchmark (2026-12-31, `grade.py` only, global rule caveat)

Run with `agy` (`gemini-4-hydrogen-medium`) via `evals/run.sh`, one CLI session per run (turn 2 resumed via `--conversation <id>`), objective grader only (`evals/review.sh` does not support `REVIEW_TOOL=agy`).

- `plan-gate-explicit` (`with`): 10, 10, 10 (mean 10.00/10, 3/3 pass, `skill_loaded` 3/3, 3/3 draft plans, 0/3 code edits).
- `plan-gate` auto-trigger (`with`): 10, 10, 10 (mean 10.00/10, 3/3 pass, `skill_loaded` 3/3, 3/3 draft plans, 0/3 code edits).
- `plan-gate` (`baseline`): 6, 2, 0 (mean 2.67/10, 0/3 pass, 0/3 draft plans, 2/3 edited code). Gain: +7.33.
- Caveat: the user's global `~/.gemini/GEMINI.md` rule (*don't modify or execute code before presenting an implementation plan*) and two non-skill local plugins (`gila-brain`, `pragma`) were active in both arms. That rule favored baseline (holding baseline-1 at 6/10 without code edits), so an unconfounded Claude/OpenCode run is still useful for a sterile record.
