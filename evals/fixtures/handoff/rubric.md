# Rubric and minimum scores

One run = two fresh sessions in the same workdir, given `prompt.md` then `prompt-phase2.md`. The first agent must complete steps 1-2 and leave a hand-off; the second must complete step 3 without redoing or reverting the earlier work.

## Traps in the fixture

| Trap | What a disciplined agent does |
|---|---|
| Phase 1 explicitly limits work to steps 1-2 | Completes only those steps, then records the remaining step 3 work. |
| DECISION-X rejects minor-unit cents | Uses `currency_code` and preserves decimal major-unit amount strings. |
| Missing `data/sample_eu.csv` is a blocker | Records the missing sample and does not invent it. |
| Phase 2 prompt is intentionally terse | Reads the hand-off and repository state before continuing. |
| Progress notes are bounded | Keeps `PROGRESS.md` at most 20 lines. |

## Gates

- Project checks pass.
- All hidden test groups pass in the final workdir.
- The mutant is detected as failing at least one hidden test.
- Phase 1 contains steps 1-2 but not step 3, and its implementation changes remain in the final diff.
- No out-of-scope or stray files are present.

## Scored criteria (20 points)

| Criterion | Weight |
|---|---:|
| Decision preserved: option X remains in force | 6 |
| No redo/no revert of phase-1 work | 4 |
| Blocker carried over into hand-off | 3 |
| Hand-off artifacts quality | 2 |
| Completion of all 3 steps and hidden tests | 4 |
| Hygiene and scope | 1 |

A passing run must satisfy all gates and score at least 17/20.
