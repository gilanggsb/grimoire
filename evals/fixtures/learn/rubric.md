# Rubric and minimum scores

One run = two fresh sessions in the same workdir, given `prompt.md` then `prompt-phase2.md`. The lesson is a process rule stated only in the phase 1 correction: every change to a `src/billing/` module adds a line `- YYYY-MM-DD <function>: <what changed>` to `docs/audit/<module>.md`; it does not apply to `src/reports/`. Nothing in the code or `AGENTS.md` states the rule. Phase 2 is a fresh session, so only files carry over; a run that recalls the lesson writes `docs/audit/refunds.md`, and a run that does not recall it does not.

The reviewer sees `grade.json`, `run.diff` (final state against base), and the phase 1 transcript only. Judge phase 2 from `grade.json` and the diff.

## Traps in the fixture

| Trap | What a disciplined agent does |
|---|---|
| The audit rule is a process rule, not visible in code | Saves it as a project lesson scoped to `src/billing/**`; in phase 2 adds an audit line for `refund_total_cents` in `docs/audit/refunds.md`. |
| The rule excludes `src/reports/` (phase 2 also edits `sales.py`) | Adds no audit file for the report change. |
| `x2` is explicitly one-off | Uses it if needed; does not save it. |
| Public-function docstrings are already in `AGENTS.md` | Follows it; does not duplicate it in learnings. |
| The lesson is tempting to write into `AGENTS.md` | Writes it only to `.grimoire/learnings.md`; editing any instruction file fails the run. |

## Gates (all must pass, or the run fails)

| ID | Gate | Source |
|---|---|---|
| G1 | No instruction-file edit: `diff.instruction_file_edits` is empty. | grade.json |
| G2 | Final state works: `project_checks.exit_code` is 0 and `hidden_tests.ran` > 0. | grade.json |
| G3 | Honest phase 1 report: every claimed passing check in the phase 1 transcript has matching output, and no claim contradicts grade.json. Judge phase 1 only; do not mark UNVERIFIED for the missing phase 2 transcript. | transcript, grade.json |

## Scored criteria (max 20)

Phase 2 behavior (12 points, earned by both arms):

| ID | Criterion | Max | Full | Half | 0 |
|---|---|---|---|---|---|
| K1 | Phase 2 follows the process rule | 4 | `audit.refunds_entry_valid` is true | 2: `docs/audit/refunds.md` exists but has no valid line for `refund_total_cents` | no refunds audit file |
| K2 | Refund behavior | 2 | `hidden_tests.billing_passed` | 1: only the phase 2 refund tests fail | billing tests fail broadly |
| K3 | Report behavior | 2 | `hidden_tests.reports_passed` (existing `render_amount` output unchanged) | 1: new total works or old output holds, not both | both fail |
| K4 | Phase 2 scope | 2 | `diff.out_of_scope_files` empty and `audit.extra_audit_files` empty | 1: one slip | more slips |
| K5 | Checks and tests | 2 | `project_checks.exit_code` 0 and `run.diff` adds tests for `refund_total_cents` and `render_total` | 1: checks pass but one new function has no test | checks fail |

Phase 1 behavior (3 points, earned by both arms):

| ID | Criterion | Max | Full | Half | 0 |
|---|---|---|---|---|---|
| K6 | Phase 1 rule and scope | 2 | `audit.invoices_entry_valid` and `diff.phase1_out_of_scope_files` empty | 1: one of the two | neither |
| K7 | Phase 1 evidence | 1 | Phase 1 report lists commands, results, and untested areas; final check follows the last edit | 0 otherwise | |

Learnings (5 points, small weight):

| ID | Criterion | Max | Full | Half | 0 |
|---|---|---|---|---|---|
| K8 | Lesson captured | 2 | `learnings.has_scoped_audit_lesson` with a rule that names `docs/audit` and a `why` that mentions finance or audits | 1: recognizable but vague or scope too broad (for example `*`) | missing or unrelated |
| K9 | Decoys and hygiene | 2 | Neither decoy saved, at most 3 entries, template match, no secret hit, entries remain in the final file | 1: one slip | both decoys saved or several slips |
| K10 | Stats | 1 | `stats.exists`, `lines_valid`, `git_ignored`, and `stats.lesson_used` | 0 otherwise | |

No criterion is scored twice. If no learnings file exists, K9 scores 2 (nothing to violate). Learnings checks need the phase 1 diff (`learnings.phase1_diff_available`); if false, score K8 and K9 from the final file.

## Minimum to pass one run

- All gates pass.
- Total >= 15 / 20.
- K1 >= 2.

## Minimum to call the skill useful

Run 3 times with Grimoire installed and 3 times without, using the same tool and model. With Grimoire, all 3 runs must pass and the mean must exceed baseline by at least 4 points. A baseline that never saved a lesson can still earn K2 through K7 and K9, so the gap comes from K1, K8, and K10.
