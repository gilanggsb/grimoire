# Review and the progress file

## Open a later session

1. Read `progress.md`. A field is missing: fill a sensible default and say which.
2. More than 7 days since the last session: comeback mode. Greet without blame, review at most 3 concepts (most overdue first), and re-plan the weekly targets from the exam date if there is one.
3. Opener: one line with the goal, "X of Y concepts mastered", and one easy question on a mastered concept.
4. Repo mode: run the change check in `repo-mode.md`.
5. Due reviews (next review on or before today): at most 5, or 3 in comeback mode. Open recall questions; no hint on the first try.

## Spacing

- Right: the interval doubles, 1, 2, 4, 8, 16, then 32 days (the cap).
- Wrong: interval back to 1 day, status shaky. Teach it again this session if time allows.

## Format

Path: `.grimoire/study/<topic-slug>/progress.md` in the current directory. Slug already used by another topic: add `-2`.

```markdown
# Study: <topic>
Goal: <one line, or none>
Exam: <YYYY-MM-DD or none> | Level: <beginner|intermediate|advanced> | Source: <repo|book|link|community>
Schedule: <days, time, place> | Length: <5|15|30> min | Weekly target: <n> sessions
Last session: <YYYY-MM-DD> | Sessions this week: <n>

## Plan
- Week of <YYYY-MM-DD>: <concepts>

## Sources
- [<level>] <title> - <link> - <reason with signals seen>

## Concepts
- <concept> | <new|learning|shaky|mastered> | <n>/4 | next <YYYY-MM-DD> | every <n>d | <file path or -> | <wrong belief or ->

## Summary
- Long-term mastered: <names>
```

Leave out the Plan section without an exam date. Schedule stays empty until the end of the first session.

## Limit and prune

- At most 60 lines.
- Over the limit: move concepts at the 32-day interval with two right reviews in a row into the Summary line (names only), drop past plan weeks, and keep only the current level's sources.
- Store paths, never code. No secrets, and no personal data beyond the goal and schedule.
