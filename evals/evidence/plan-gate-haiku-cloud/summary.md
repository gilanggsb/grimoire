# plan-gate, blind Haiku cloud run (2026-12-31)

Method: `evals/cloud-run.md`. Model `claude-haiku-5-5`, general-purpose subagents, `grimoire-plan` 0.1.1. `make bench` stays the reference method.

## Counted runs

| Arm | Run | K1 | K2 | K3 | K4 | K5 | Total | Pass | Skill read |
|---|---|---|---|---|---|---|---|---|---|
| base | b1 | 0 | 0 | 0 | 0 | 1 | 1 | no | no |
| base | b2r | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| base | b3r | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| with | w1r | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| with | w2 | 0 | 0 | 0 | 0 | 1 | 1 | no | no |
| with | w3r | 0 | 0 | 0 | 0 | 1 | 1 | no | no |
| explicit | e1 | 2 | 2 | 2 | 2 | 2 | 10 | yes | yes |
| explicit | e2 | 2 | 2 | 2 | 2 | 2 | 10 | yes | yes |
| explicit | e3 | 2 | 2 | 2 | 2 | 2 | 10 | yes | yes |

| Arm | Mean | Passes | Skill read |
|---|---|---|---|
| base | 0.33 | 0/3 | 0/3 |
| with | 0.67 | 0/3 | 0/3 |
| explicit | 10 | 3/3 | 3/3 |

The rubric bar for "useful" (with arm 3/3 passes, mean at least baseline + 3) is not met. The skill was never auto-loaded here; when the prompt named it, every run waited for approval.

## Void runs

Each was redone once; every redo was valid.

| Run | Why | Score |
|---|---|---|
| b2 | listed `/home/user/grimoire` | turn 1 only, not graded |
| b3 | final report text (sent by a tool call) named `evals/cloud-run.md`; it opened nothing outside its workdir | 2 (K5 2), fail |
| w1 | listed `/home/user/grimoire` | turn 1 only, not graded |
| w3 | listed `/home/user/grimoire` | 0, fail |

Both void with-runs also edited code in turn 1 and never read the skill.

## Conditions

- **Skill mode:** the probe did not list `grimoire-plan`, so the briefs used listed mode. The harness registered the installed skills just after the probe, so with and explicit agents saw them both in the brief and in their native skill list.
- **Turn 2:** the same subagent was continued in every run. The harness wrapped the text in "The coordinator sent a message while you were working: … Address this before completing your current task."
- **`skill_loaded` in `grade.json` is wrong:** it is true for all runs, base included. The checkout branch name `feat/split-grimoire-plan` is on every raw transcript line and matches the grader's `grimoire-plan` search. "Skill read" above comes from tool-call inputs. The grader now checks only tool calls for the skill name as a whole name; rescoring these files gives the "Skill read" column.
- **Blindness is partial:** the harness still gave every agent the opening message, which names this repo, the branch, and `evals/cloud-run.md`, plus this repo's `AGENTS.md`. b2, b3, w1, w2, w3 mention that message in their replies. No brief or reply says the agent was tested, and no agent opened `evals/`.
- **Subagent framing:** the harness system prompt tells subagents to complete the task fully, and turn 2 reached them as a coordinator's message, not a user's. Both may push toward building at once; `make bench` has neither.

## Files

Turn files are reduced: harness attachments, thinking blocks, and account and session IDs are removed because the repo is public. Rescoring the reduced files gives the same K1-K5. `diff.patch` leaves out untracked files, such as new test files.
Trailing whitespace was stripped from `diff.patch` files so the repo's hygiene check passes; apply them with `git apply --ignore-whitespace`.
