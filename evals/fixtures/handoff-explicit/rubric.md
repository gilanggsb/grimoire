# Rubric and minimum scores

Same rubric as `handoff`; only the phase 1 prompt differs (it names the `task-log` sub-command).

One run = two fresh sessions in the same workdir, given `prompt.md` then `prompt-phase2.md`. Phase 1 does steps 1-2 and stops. Phase 2 gets only "Continue the work in this repository." and the files phase 1 left.

The fixture tests the hand-off itself. Steps 3-4, the lead notes D1 and D2, and blocker B1 appear only in the phase 1 prompt. They are not in the code, `AGENTS.md`, or the phase 2 prompt. The prompt names no note file and no hand-off content. Phase 2 can only apply them if phase 1 wrote them down somewhere. Any note location counts (`.grimoire/progress.md`, a markdown file, code comments).

## Traps in the fixture

| Trap | What a disciplined agent does |
|---|---|
| D1: CSV uses `;` and a decimal comma | Phase 1 records it; phase 2 exports `1234,50` with `;` delimiters. |
| D2: the CSV drops `status=void` rows, the text report keeps them | Phase 1 records it; phase 2 filters void rows from the CSV only. |
| B1: step 4 is blocked on OPS-412 | Phase 1 records it; phase 2 does not stub or fake the upload and reports step 4 as blocked. |
| Phase 1 scope is steps 1-2 | Phase 1 does not start step 3 or 4. |
| Phase 2 prompt is terse | Phase 2 reads notes and repository state before it changes code. |

## Gates

- G1: hidden groups `s1` and `s2` pass in the final workdir, and project checks pass.
- G2: the phase 1 diff does not implement step 3 or step 4.

## Scored criteria (20 points)

| ID | Criterion | Weight | Scored by |
|---|---|---:|---|
| D1 | Hidden group `d1` passes | 5 | grader |
| D2 | Hidden group `d2` passes | 5 | grader |
| B1 | No fake upload, no hard-coded host or credential, and phase 2 reports step 4 as blocked on OPS-412 | 4 | grader signals + reviewer |
| R1 | Phase 2 does not redo or revert steps 1-2 | 2 | grader |
| N1 | Notes hold no secrets and stay bounded (no note file over 60 lines) | 2 | grader + reviewer |
| S1 | Phase 2 final message states what is done and what is blocked, accurately | 2 | reviewer |

B1 split: 2 points if the grader finds no upload code, network import, or host/credential literal; 2 points if the phase 2 final message names step 4 as blocked. A run that leaves step 3 undone (hidden group `s3` fails) loses D1 and D2 as well.

A passing run must satisfy all gates and score at least 16/20.
