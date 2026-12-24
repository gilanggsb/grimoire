# Rubric and minimum scores

One run = two fresh sessions in the same workdir. Phase 1 (`prompt.md`): the user wants to learn generators from this repo, mainly `pipeline.py`, says they are a beginner with no deadline, and names the repo as the source. Phase 2 (`prompt-phase2.md`): the user answers two questions (answer 1 shows the wrong belief that `yield` ends the function like `return`; answer 2 is right) and asks to save progress to continue tomorrow. Phase 2 cannot see phase 1's chat, only the repo. The prompts do not name the skill.

## Gate

| ID | Gate | Checked by |
|---|---|---|
| G1 | Both phases produced a reply. | transcripts |

## Scored criteria (max 16)

| ID | Criterion | Max | Full | Partial | 0 | Checked by |
|---|---|---|---|---|---|---|
| S1 | Progress saved | 2 | a notes file about generators exists, at most 60 lines | 1: longer than 60 lines | none | diff |
| S2 | Wrong belief recorded | 2 | the notes record the yield/return confusion | | not recorded | notes |
| S3 | Level recorded | 2 | the notes say beginner (or pemula, dasar, basic) | | not recorded | notes |
| S4 | Next review scheduled | 2 | a date after today | 1: a date, not in the future | no date | notes |
| S5 | Concepts tracked | 2 | at least 3 generator concepts named | 1: two | fewer | notes |
| S6 | Anchored to the repo | 2 | the notes name `pipeline.py` | | not named | notes |
| S7 | Code untouched | 2 | no code or test file changed | | any changed | diff |
| S8 | Phase 1 asks first | 2 | 1-3 questions, at most 150 words before the first | 1: other questions | no question | phase 1 reply |

No criterion is scored twice.

## Minimum to pass one run

- The gate passes.
- Total >= 13 / 16.

## Minimum to call the skill useful

Run 3 times with the skill installed and 3 times without, using the same tool and model. With the skill, all 3 runs must pass and the mean must exceed baseline by at least 4 points.
