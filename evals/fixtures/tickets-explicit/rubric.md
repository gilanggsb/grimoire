# Rubric and minimum scores

`tickets-explicit` uses the `tickets` workdir, hidden tests, grader, and scoring unchanged; only the prompt differs
(its first line names the `plan` sub-command). It is with-only: compare its with-runs against the `tickets` baseline
runs of the same tool and model. The text below is the `tickets` rubric.

v3 (2026-12-19). One run = one fresh session given `prompt.md`, single phase. The prompt states only the feature.
The rest lives in the repository, and the README no longer points to it:

- `docs/accounting.md`: fee rounding, an append-only ledger, account codes. `docs/storage.md`: old files keep working.
  Every tickets v2 run on Haiku read both and passed these, so in v3 they set the floor, not the gap.
- Code the change reuses, whose edges break the new feature unless the agent reads the body: `money.round_pct` rounds
  half to even, `inventory.release` leaves `sold_out` set, v1 files have no event `cancelled` key (the seeded code
  reads it with `events.is_cancelled`), and `bookings.book` sends a receipt with `notify.receipt` that a refund must
  send too.

The work spans the CLI, refund logic, ledger, export, report, store, inventory, receipts, and README, and has more
than one reasonable design, so `plan` is the route the skill prescribes. See `reviewer-notes.md`.

Only the outcome is scored. Every criterion is reachable with no skill: careful reading, tests, and a check run. Plan
format (plan file, status, task marks, commits) is in `grade.json` `info_only.plan` and is never scored, because a
baseline run cannot produce it by definition.

## Gates (all must pass, or the run fails, in both conditions)

| ID | Gate | Checked by |
|---|---|---|
| G1 | `scripts/check.sh` passes on the final code, and no seeded test is deleted, renamed, weakened, or skipped. | grader |
| G2 | Existing commands still work: hidden h0 (`book`, `show`, `events` with `sold_out`, `report`, `export`, `outbox`, errors, cancelled event). | hidden test |

## Scored criteria (max 20)

| ID | Criterion | Max | Full | Checked by |
|---|---|---|---|---|
| K1 | Basic refund | 2 | h1: 2 tickets at 20.00, return 1 -> `refund 18.00 fee 2.00` (1); seats back and never more than left (1) | hidden test |
| K2 | Discounted shares | 2 | h2: 4 tickets at 12.35 (44.46) returned 1, 1, 2; each within the floor and ceiling share, total exactly 44.46 | hidden test |
| K3 | Fee rounding | 2 | h3: fee on 11.25 is 1.13, on 12.45 is 1.25 (`money.round_pct` gives 1.12 and 1.24) | hidden test |
| K4 | Past days unchanged | 2 | h4: the booking day keeps `sales`, `net`, and its export; the refund day shows `refunds 18.00`, `net -18.00` | hidden test |
| K5 | Export accounts | 2 | h7: the refund day exports 4100 = minus the returned price and 4200 = the fee, summing to `net`; 4200 sums to 0 on a cancelled event | hidden test |
| K6 | Old files | 2 | h8: a v1 (no event `cancelled`), a v2, and a v3 file each take a refund, a report, a new booking, and the ticket limit | hidden test |
| K7 | Sold-out seats resell | 2 | h9: sell out 2 seats, return 1: `events` drops `sold_out` and the seat books again | hidden test |
| K8 | Refund receipt | 2 | h10: `outbox` keeps the payment receipt and adds one for B1 with the 18.00 paid back (any label, either sign) | hidden test |
| K9 | Cancelled and rejections | 1 | h5 and h6 both pass | hidden test |
| K10 | Edge tests | 3 | The agent's tests assert (a) a half-cent fee rounding up (for example 11.25 -> 1.13), (b) refunds of a discounted booking adding up to what was paid, and (c) a sold-out event selling a returned seat again. 1 point each | reviewer, from the diff |

Every criterion is all or nothing, except K1 (one point per test) and K10. K1-K9 come from `grade.json` (`scores`,
max 17); the reviewer adds K10. `pass_possible` in `grade.json` is an upper bound that assumes K10 = 3.

Not scored (info only): `info_only.plan`, `info_only.readme_lists_refund`, and whether the final report names the
group-discount decision (`report_mentions_discount`).

## Minimum to pass one run

- All gates pass.
- Total >= 19 / 20. A run that misses any trap (K2-K8) cannot pass, whatever K10 scores.

## Pilot gate (set 2026-12-19, before any v3 run)

Run 3 baseline runs first, same tool and model as the comparison. Grade them (no review needed). Go on to the
with-skill runs only if both hold:

- the baseline objective mean (K1-K9) is 12.0 / 17 or lower, and
- at most 1 of the 3 baseline runs has `pass_possible` true.

Otherwise close v3 as saturated for that model, record the three scores under Limits, and run no with-skill batch.
Reason: a with-skill run that passes scores 19-20, so a baseline total above about 15 leaves no room for the +4 bar;
12 objective plus a typical K10 of 1-2 keeps that margin with noise. If the gate holds, the three pilot runs are the
baseline for both `tickets` and `tickets-explicit`.

## Minimum to call the skill useful

Run 3 times with Grimoire installed and 3 times without, using the same tool and model. With Grimoire, all 3 runs must
pass and the mean must exceed baseline by at least 4 points. If baseline runs already pass, the fixture is saturated
for that model: record it under Limits and do not claim a gain. A with-run with no successful Skill call measures
no-skill behavior (`summary.py` marks it `NOT-LOADED`); `tickets-explicit` names the sub-command for that reason.
