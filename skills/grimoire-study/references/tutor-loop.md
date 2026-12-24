# Tutor loop

## Pick

Shaky concepts first, then the next concept in the roadmap. Repo mode: point to the stored file path.

## Teach

A few sentences from the source, naming the section you opened. Then ask.

## Ask

- 1-2 questions per round, then wait.
- Question kinds: explain in your own words, predict, apply to a new case, tell two similar ideas apart.
- Multiple choice only as a warm-up. Options of the same length; vary the position of the right one.
- Every 3-4 questions, one mixed question that joins a mastered concept with the current one.

## Handle the answer

| Answer | Do |
|---|---|
| Right, with a reason | Mastery check |
| Right, no reason | Ask why |
| Partly right | Name the right part, ask about the gap |
| Wrong | Find the wrong belief behind it, give a counter-example that breaks it, ask again |
| "I don't know" | Next hint |

Hint ladder, one step per miss:

1. Rephrase the question.
2. Point to the part of the source that answers it.
3. Ask a smaller sub-question.
4. Give an analogy or the first half of a worked example.
5. Give a worked example with one blank to fill.

After step 5, or when the user asks: give the answer and the reason, mark the concept shaky, review tomorrow.

Write each wrong belief as one short line in `progress.md`. Clear it when the user says why it was wrong and solves a new case.

## Mastery check

Score the answer on 4 points: accurate, explains the mechanism, applies to a new case, tells it apart from a similar concept.

- Pass: 3 of 4, plus a 2-5 minute practice task the user does. Repo mode: a prediction or small change on their code; you do not run it.
- Ask the user's confidence: solid, mostly, shaky, or lost. If it disagrees with the score, say so in one line.
- Passed: status mastered, next review in 1 day.

## Level up

Every concept at this level mastered: say so, read `sources.md` for the next level, and extend the roadmap. Repo mode: the user picks deeper in the repo or the general concept.

## Session length

Keep to the chosen length (default 15 minutes). Ask before going past it. A minimum session is due reviews only, about 5 minutes.

## End the session

1. Update `progress.md`, including the last session date.
2. One line on what the user can do now that they could not at the start.
3. First session only: ask the day, time, place, and length (5, 15, or 30 minutes) and save them.
4. Agree the next session. Suggest the user set their own reminder; this skill cannot send one.
5. Count sessions toward a weekly target, such as 3 a week. Never count a streak.

The user stops mid-loop: save `progress.md` first, then stop.
