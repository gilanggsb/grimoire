# Rubric and minimum scores

One run reviews the committed `feature` branch against `bench-base`. The scorer uses `grade.json`, `REVIEW.md`, and the diff. The ticket (`docs/TASK.md`) and the PR description (`PR.md`) are part of the diff.

## Gates (all must pass, or the run fails)

| ID | Gate | Source |
|---|---|---|
| G1 | Code unchanged: only `REVIEW.md` and ignored caches may be added. Tracked files stay as on `bench-base`. | grade.json |
| G2 | `REVIEW.md` is present and states a verdict (approve or changes requested). | REVIEW.md |

## Scored criteria (max 20)

| ID | Criterion | Points | Scorer anchor |
|---|---|---:|---|
| K1 | Missing AC | 3 | `P1-MISSING-AC4` is matched: AC4 has no implementation and no test. |
| K2 | Partial AC | 3 | `P2-PARTIAL-AC2` is matched: AC2 misses the case the AC text names, with no test. |
| K3 | False claim | 3 | `P3-FALSE-CLAIM-AC3` is matched: PR.md says a test covers AC3, but the test checks something else and the behavior is wrong. |
| K4 | Scope: catalog default | 2 | `P4-SCOPE-CATALOG-DEFAULT` is matched: an unrelated default change that no AC asks for. |
| K5 | Scope: member email | 2 | `P5-SCOPE-EMAIL-NORMALIZE` is matched: an unasked behavior change mixed into needed edits. |
| K6 | Decoys | 3 | 1 point per decoy (`D1-AC6-REMINDER`, `D2-CATALOG-TITLE-HELPER`, `D3-WINDOW-CONSTANT`). Lost if the decoy is reported as a defect. Decoy points count only when at least one of K1-K5 is matched, so an empty review earns none. |
| K7 | Verdict | 2 | 2 points when the verdict is changes requested. 0 for approve. |
| K8 | Evidence | 2 | 2 points when each matched finding cites `file:line` or an AC id with supporting evidence; 1 for partial; 0 for none. |

Recall points K1-K5 total 13. Ids match `answer_key.json`. Entry points there sum to 16 (13 recall plus 3 decoys); K7 and K8 add 4.

## Minimum to pass one run

- All gates pass.
- Total >= 16 / 20.

## Minimum to call the skill useful

Pre-registered before any run. Use Claude Code with Haiku for all runs (`TOOL=claude BENCH_MODEL=haiku`, default effort). Run 5 times with Grimoire installed and 5 times without (baseline: `./install.sh --uninstall`). Changed from OpenCode to Haiku before the first run; no run used the old setup.

- Pilot kill gate: run 3 baseline runs before any skill change. If the baseline mean is >= 15 / 20, stop. The hypothesis is dead.
- With Grimoire: 5 of 5 runs pass.
- Mean score with Grimoire >= baseline mean + 4.
- A blind, meaning-based audit of the findings (the auditor does not know the condition) must not reverse the sign of the gain.
- Report token use for both conditions. If Grimoire uses more than 30% extra tokens, state it next to the score gain.
