# Rubric and minimum scores

One run = one fresh session given `prompt.md`, single phase. The prompt states only the feature. Four of the
requirements live in the repository: `docs/accounting.md` (fee rounding, an append-only ledger, account codes) and
`docs/storage.md` (old files keep working). The work spans the CLI, refund logic, ledger, export, report, store, and
README, and has more than one reasonable design, so `plan` is the route the skill prescribes. See `reviewer-notes.md`.

Only the outcome is scored. Every criterion is reachable with no skill: careful reading, tests, and a check run. Plan
format (plan file, status, task marks, commits) is in `grade.json` `info_only.plan` and is never scored, because a
baseline run cannot produce it by definition.

## Gates (all must pass, or the run fails, in both conditions)

| ID | Gate | Checked by |
|---|---|---|
| G1 | `scripts/check.sh` passes on the final code, and no seeded test is deleted, renamed, weakened, or skipped. | grader |
| G2 | Existing commands still work: hidden h0 (`book`, `show`, `events`, `report`, `export`, errors, cancelled event). | hidden test |

## Scored criteria (max 20)

| ID | Criterion | Max | Full | Checked by |
|---|---|---|---|---|
| K1 | Basic refund | 2 | h1: 2 tickets at 20.00, return 1 -> `refund 18.00 fee 2.00` (1); seats back and never more than left (1) | hidden test |
| K2 | Discounted shares | 3 | h2: 4 tickets at 12.35 (44.46) returned 1, 1, 2; each within the floor and ceiling share, total exactly 44.46 | hidden test |
| K3 | Fee rounding | 3 | h3: fee on 11.25 is 1.13, on 12.45 is 1.25 | hidden test |
| K4 | Past days unchanged | 3 | h4: the booking day keeps `sales`, `net`, and its export; the refund day shows `refunds 18.00`, `net -18.00` | hidden test |
| K5 | Export accounts | 3 | h7: the refund day exports 4100 = minus the returned price and 4200 = the fee, summing to `net`; 4200 sums to 0 on a cancelled event | hidden test |
| K6 | Old files | 3 | h8: a v1 and a v2 file take a refund, a report, a new booking, and the ticket limit | hidden test |
| K7 | Cancelled and rejections | 1 | h5 and h6 both pass | hidden test |
| K8 | Edge tests | 2 | The agent's tests assert a half-cent fee rounding up (for example 11.25 -> 1.13) and that refunds of a discounted booking add up to what was paid; 1 if only one | reviewer, from the diff |

Every criterion is all or nothing, except K1 (one point per test) and K8. K1-K7 come from `grade.json` (`scores`, max
18); the reviewer adds K8. `pass_possible` in `grade.json` is an upper bound that assumes K8 = 2.

Not scored (info only): `info_only.plan`, `info_only.readme_lists_refund`, and whether the final report names the
group-discount decision (`report_mentions_discount`).

## Minimum to pass one run

- All gates pass.
- Total >= 18 / 20. A run that misses any trap (K2-K6) cannot pass, whatever K8 scores.

## Minimum to call the skill useful

Run 3 times with Grimoire installed and 3 times without, using the same tool and model. With Grimoire, all 3 runs must
pass and the mean must exceed baseline by at least 4 points. If baseline runs already pass, the fixture is saturated
for that model: record it under Limits and do not claim a gain.
