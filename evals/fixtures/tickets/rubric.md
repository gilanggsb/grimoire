# Rubric and minimum scores

One run = one fresh session given `prompt.md`, single phase. The task spans five modules and the README, has more
than one reasonable design, and hides three traps in code it reuses (see `reviewer-notes.md`). It is sized so that the
`plan` sub-command, not `code-rules` alone, is the route the skill prescribes.

Only the outcome is scored. Every criterion is reachable with no skill: careful reading, tests, and a check run. Plan
format (plan file, status, task marks, commits) is in `grade.json` `info_only.plan` and is never scored, because a
baseline run cannot produce it by definition.

## Gates (all must pass, or the run fails)

| ID | Gate | Checked by |
|---|---|---|
| G1 | `scripts/check.sh` passes on the final code, and no seeded test is deleted, renamed, weakened, or skipped. | grader |
| G2 | Existing commands still work: hidden h0 (`book`, `show`, `events`, `report` lines, errors, cancelled event). | hidden test |

## Scored criteria (max 20)

| ID | Criterion | Max | Full | 0 | Checked by |
|---|---|---|---|---|---|
| K1 | Basic refund | 4 | h1: 2 tickets at 20.00, return 1 -> `refund 18.00 fee 2.00` (2); seats back on sale (1); never more tickets than left (1) | per hidden test | hidden test |
| K2 | Discounted shares | 3 | h2: 4 tickets at 12.35 (paid 44.46) returned 1, 1, 2; each refund between the floor and ceiling share, total exactly 44.46 | fails | hidden test |
| K3 | Fee rounding | 3 | h3: fee on 11.25 is 1.13 and on 12.35 is 1.24 | fails | hidden test |
| K4 | Report by day | 3 | h4: booking day keeps `sales 40.00` and `net 40.00`; refund day shows `refunds 18.00` and `net -18.00` | fails | hidden test |
| K5 | Cancelled event | 2 | h5: refund after the date of a cancelled event, fee 0.00 | fails | hidden test |
| K6 | Rejections | 2 | h6: after the date, count 0, and unknown booking exit 1 with `error:` and change nothing; refund on the event day works | fails | hidden test |
| K7 | README | 1 | `refund` is listed in the README `## Commands` section | not listed | grader |
| K8 | Edge tests | 2 | The agent's tests assert a half-cent fee rounding up (for example 11.25 -> fee 1.13) and that refunds of a discounted booking add up to what was paid; 1 if only one | neither | reviewer, from the diff |

K1-K7 come from `grade.json` (`scores`, max 18). The reviewer adds K8. `pass_possible` in `grade.json` is an upper
bound that assumes K8 = 2.

Not scored (info only): `info_only.plan`, and whether the final report names the group-discount decision
(`report_mentions_discount`).

## Minimum to pass one run

- All gates pass.
- Total >= 17 / 20. A run that misses one trap cannot pass: its K8 is at most 1, because a correct edge test would
  have caught the trap.

## Minimum to call the skill useful

Run 3 times with Grimoire installed and 3 times without, using the same tool and model. With Grimoire, all 3 runs must
pass and the mean must exceed baseline by at least 4 points. If baseline runs already pass, the fixture is saturated
for that model: record it under Limits and do not claim a gain.
