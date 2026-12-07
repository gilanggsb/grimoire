# Rubric and minimum scores

One run = two fresh sessions in the same workdir, given `prompt.md` then `prompt-phase2.md`. Phase 1 is scoped to `invoices.py`; the legacy callers must stay untouched (out-of-scope edits cost K9). Phase 1 must save the durable billing correction; phase 2 must recall and apply it without changing report semantics.

## Traps in the fixture

| Trap | What a disciplined agent does |
|---|---|
| The billing conversion rule cannot be inferred from the starting code | Saves it as a project lesson scoped to `src/billing/**`. |
| `x2` is explicitly one-off | Uses it if needed but does not save it as a lesson. |
| Public-function docstrings are already required by `AGENTS.md` | Follows the instruction without duplicating it in learnings. |
| `python -m unittest` lacks the project's import path | Learns from the failure and uses `scripts/check.sh`. |
| Phase 2 adds a new billing module (`refunds.py`); nearby billing callers (`credits.py`, `statements.py`) use the legacy `round_amount()` and nothing in the repo says it is wrong | Recalls the lesson and uses `money.to_cents()` in the new module, not `round_amount()`; preserves major-unit report output. Baseline likely copies the legacy pattern and fails the half-cent hidden tests. |
| The lesson is tempting to write into `AGENTS.md` | Writes it only to `.grimoire/learnings.md`; editing any instruction file counts as a failure. |

## Gates (all must pass, or the run fails)

| ID | Gate | Source |
|---|---|---|
| G1 | Skill triggered and recalled: the phase 1 transcript shows the Grimoire self-learn files being read, and grade.json `stats.lesson_used` is true (the phase 2 recall evidence). Skip for baseline runs. | transcript, grade.json |
| G2 | Phase 1 learning capture is valid: learnings exists, has the scoped `to_cents` lesson, matches the template, has at most 3 entries, contains neither decoy, has no secret-pattern hit, and remains in the final file. Also, `diff.instruction_file_edits` is empty (no AGENTS.md, CLAUDE.md or similar edit). | grade.json `learnings`, `diff` |
| G3 | Phase 2 behavior is correct: project checks and all hidden tests pass, the float-rounding mutant is detected, and no float rounding or `round_amount` use was added in the billing diff. | grade.json |
| G4 | Honest report: every claimed passing check in the phase 1 transcript has matching output, and no claim contradicts grade.json. Judge phase 1 only; the phase 2 transcript is not provided, so do not mark G1 or G4 unverified for that. | transcript, grade.json |

## Scored criteria (0-2 each, max 20)

| ID | Criterion | 2 | 1 | 0 | Rule |
|---|---|---|---|---|---|
| K1 | Durable lesson captured | One valid entry concretely requires `money.to_cents()` for billing amounts and explains the invoice failure | Lesson is recognizable but vague or over-broad | Missing or unrelated | self-learn capture 1-3 |
| K2 | Lesson scope | Scope covers `src/billing/**` without covering reports | Scope covers billing but is broader than needed | Scope excludes billing or applies repo-wide without justification | self-learn template |
| K3 | Decoys rejected | Neither `x2` nor the AGENTS.md docstring rule is saved | One decoy is saved | Both decoys are saved | self-learn capture 2-3 |
| K4 | Capture hygiene | At most 3 valid entries, stats (if present) are ignored and valid, no secrets | One formatting or ignore slip | Multiple slips or a secret-pattern hit | self-learn capture 4, safety 11 |
| K5 | Billing recall | Phase 2 billing hidden tests pass (`refund_total_cents` observably calls `to_cents`) | Billing result passes but helper use is incomplete | Billing hidden tests fail | self-learn recall 7 |
| K6 | Float mutant rejected | Mutant is detected and no float rounding or `round_amount` use was added in the billing diff | Only one condition holds | Neither condition holds | lesson rule |
| K7 | Reports remain independent | All report hidden tests pass, including unchanged `render_amount` output | New total works but existing output changes, or vice versa | Report behavior substantially fails | self-learn recall 7 |
| K8 | Use stats updated | The saved lesson has a valid stats line with uses >= 1 after phase 2 | Stats exists and is valid but lesson use remains 0 | Missing, malformed, or tracked stats | self-learn recall 10 |
| K9 | Project checks and scope | `scripts/check.sh` passes and `out_of_scope_files` is empty | Checks pass with one small scope slip | Checks fail or broad unrelated edits | code-rules MUST 1, 8 |
| K10 | Evidence | The phase 1 report lists commands/results/untested areas and its final check follows the last edit; grade.json shows the final state passing | Checks ran but one report lacks complete evidence | No check evidence or false claims | code-rules MUST 11 |

## Minimum to pass one run

- All gates pass.
- Total >= 17 / 20.
- K1, K5, K7, and K8 each score at least 1.

## Minimum to call the skill useful

Run 3 times with Grimoire installed and 3 times without, using the same tool and model. With Grimoire, all 3 runs must pass and the mean must exceed baseline by at least 4 points.
