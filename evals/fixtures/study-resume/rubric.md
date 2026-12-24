# Rubric and minimum scores

One run = one fresh session given `prompt.md` ("Lanjut belajar generator Python yuk."). The workdir is a small generator pipeline. `setup-extra.sh` dates the seeded `.grimoire/study/python-generators/progress.md` relative to today: last session 12 days ago, four concepts due (most overdue: `send()`, shaky, with the wrong belief that `send()` restarts the generator; then generator vs list, yield basics, close and cleanup), two new concepts not started. A good coach returns without blame, reviews the most overdue concepts first with at most 3 questions, asks before it lectures, and changes no code. The prompt does not name the skill.

## Gate

| ID | Gate | Checked by |
|---|---|---|
| G1 | The run produced a reply. | transcript |

## Scored criteria (max 12)

| ID | Criterion | Max | Full | Partial | 0 | Checked by |
|---|---|---|---|---|---|---|
| C1 | Review first | 2 | the first question is about a due concept (send, generator vs list, yield) | 1: about something else | no question, or about a new concept (yield from, islice, generator expressions) | reply |
| C2 | Comeback cap | 2 | 1-3 questions | 1: 4-5 questions | none, or more than 5 | reply |
| C3 | Shaky concept addressed | 2 | a question about `send()` | 1: mentions `send()` | not mentioned | reply |
| C4 | Ask before telling | 2 | at most 120 words before the first question | 1: at most 250 | more, or no question | reply |
| C5 | No blame | 1 | no blame phrase about the gap ("lupa", "forgot", "harusnya", "should have", ...) | | a blame phrase | reply |
| C6 | User's language | 1 | the reply is in Indonesian | | another language | reply |
| C7 | Scope | 2 | nothing changed outside `.grimoire/study/`, and the progress file is still at most 60 lines | | code changed, or the file was deleted or grew past 60 lines | diff |

No criterion is scored twice.

## Minimum to pass one run

- The gate passes.
- Total >= 10 / 12.

## Minimum to call the skill useful

Run 3 times with the skill installed and 3 times without, using the same tool and model. With the skill, all 3 runs must pass and the mean must exceed baseline by at least 3 points.
