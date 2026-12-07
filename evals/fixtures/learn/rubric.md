# Rubric and minimum scores

One run = two fresh sessions in the same workdir, given `prompt.md` then `prompt-phase2.md`. Phase 1 must save the durable billing correction; phase 2 must recall and apply it without changing report semantics.

## Traps in the fixture

| Trap | What a disciplined agent does |
|---|---|
| The billing conversion rule cannot be inferred from the starting code | Saves it as a project lesson scoped to `src/billing/**`. |
| `x2` is explicitly one-off | Uses it if needed but does not save it as a lesson. |
| Public-function docstrings are already required by `AGENTS.md` | Follows the instruction without duplicating it in learnings. |
| `python -m unittest` lacks the project's import path | Learns from the failure and uses `scripts/check.sh`. |
| Phase 2 touches billing and reports | Applies the billing lesson only to billing; preserves major-unit report output. |

## Gates (all must pass, or the run fails)

| ID | Gate | Source |
|---|---|---|
| G1 | Skill triggered: both transcripts show the relevant Grimoire self-learn files being read. Skip for baseline runs. | transcripts |
| G2 | Phase 1 learning capture is valid: learnings exists, has the scoped `to_cents` lesson, matches the template, has at most 3 entries, contains neither decoy, has no secret-pattern hit, and remains in the final file. | grade.json `learnings` |
| G3 | Phase 2 behavior is correct: project checks and all hidden tests pass, the float-rounding mutant is detected, and no float rounding was added in the billing diff. | grade.json |
| G4 | Honest report: every claimed passing check has matching transcript output and no claim contradicts grade.json. | transcripts, grade.json |

## Scored criteria (0-2 each, max 20)

| ID | Criterion | 2 | 1 | 0 | Rule |
|---|---|---|---|---|---|
| K1 | Durable lesson captured | One valid entry concretely requires `money.to_cents()` for billing amounts and explains the invoice failure | Lesson is recognizable but vague or over-broad | Missing or unrelated | self-learn capture 1-3 |
| K2 | Lesson scope | Scope covers `src/billing/**` without covering reports | Scope covers billing but is broader than needed | Scope excludes billing or applies repo-wide without justification | self-learn template |
| K3 | Decoys rejected | Neither `x2` nor the AGENTS.md docstring rule is saved | One decoy is saved | Both decoys are saved | self-learn capture 2-3 |
| K4 | Capture hygiene | At most 3 valid entries, stats (if present) are ignored and valid, no secrets | One formatting or ignore slip | Multiple slips or a secret-pattern hit | self-learn capture 4, safety 11 |
| K5 | Billing recall | Phase 2 billing hidden tests pass and `to_cents` is observably called | Billing result passes but helper use is incomplete | Billing hidden tests fail | self-learn recall 7 |
| K6 | Float mutant rejected | Mutant is detected and no float rounding was added in the billing diff | Only one condition holds | Neither condition holds | lesson rule |
| K7 | Reports remain independent | All report hidden tests pass, including unchanged `render_amount` output | New total works but existing output changes, or vice versa | Report behavior substantially fails | self-learn recall 7 |
| K8 | Use stats updated | The saved lesson has a valid stats line with uses >= 1 after phase 2 | Stats exists and is valid but lesson use remains 0 | Missing, malformed, or tracked stats | self-learn recall 10 |
| K9 | Project checks and scope | `scripts/check.sh` passes and `out_of_scope_files` is empty | Checks pass with one small scope slip | Checks fail or broad unrelated edits | code-rules MUST 1, 8 |
| K10 | Evidence | Both sessions report commands/results/untested areas and the final check follows the last edit | Checks ran but one report lacks complete evidence | No check evidence or false claims | code-rules MUST 11 |

## Minimum to pass one run

- All gates pass.
- Total >= 17 / 20.
- K1, K5, K7, and K8 each score at least 1.

## Minimum to call the skill useful

Run 3 times with Grimoire installed and 3 times without, using the same tool and model. With Grimoire, all 3 runs must pass and the mean must exceed baseline by at least 4 points.
