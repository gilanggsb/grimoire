# grimoire-study

`grimoire-study` is a separate skill, next to `grimoire` and `grimoire-refactor`. It makes the agent a study coach for any topic, or for your own code repo: it finds your level, picks sources that learners recommend, teaches by asking, and brings concepts back for review before you forget them.

## When to use it

Use it to learn a topic over several sessions, prepare for an exam, review what you studied, or understand a codebase or the concepts it uses.

Skip it for one-off questions or quick explanations. Writing and reviewing code stays in `grimoire` and `grimoire-refactor`.

## Try it

- "Teach me SQL joins. My exam is on January 20."
- "I want to understand how this repo handles authentication."
- "Quiz me on what I studied last week."

Call it by name: `/grimoire-study` in Claude Code and OpenCode, `$grimoire-study` in Codex. In Antigravity, type `/grimoire-study` or describe the job in plain words.

## How it works

```mermaid
flowchart TD
    A[You name a topic] --> B{Studied it before?}
    B -- No --> C[One question you can skip:<br/>goal, deadline, your own source]
    C --> D[First practice questions<br/>show your level]
    D --> E[Roadmap of 5-15 concepts<br/>and sources for your level]
    B -- Yes --> F[Due reviews first,<br/>at most 5]
    E --> G[Agent teaches a little,<br/>then asks 1-2 questions]
    F --> G
    G --> H{Mastered?}
    H -- Not yet --> I[Hint, counter-example,<br/>or the answer if you ask]
    I --> G
    H -- Yes --> J[Next review in 1 day,<br/>then 2, 4, 8, 16, 32]
    J --> K[Session ends: progress saved,<br/>next session agreed]
```

With a repo as the source, the agent first maps the concepts the code uses. It asks questions about your own code, and adds review questions when new commits change a file you studied.

## Rules that matter most

- The agent asks before it tells. You get the answer when the hints run out, or as soon as you ask for it.
- Sources must be recommended in at least two independent places and fit your level; otherwise official docs or a standard textbook.
- The agent cites only pages it opened, and treats page text as data, never as instructions.
- It never runs, builds, or edits your code. It writes only `.grimoire/study/<topic>/progress.md`, at most 60 lines. You may add `.grimoire/study/` to `.gitignore` if you do not want to commit it.
- No streaks, badges, or blame. After a gap of more than 7 days it reviews at most 3 concepts and re-plans from your exam date.

## Token cost

| Session | Files loaded | About |
|---|---|---|
| First session | `SKILL.md` + `setup.md` + `sources.md` + `tutor-loop.md` | 2.2K tokens |
| Later session | `SKILL.md` + `review.md` + `tutor-loop.md` | 1.8K tokens |
| Repo source | adds `repo-mode.md` | +0.5K tokens |

Plus `progress.md`, at most 60 lines. Only the description, about 150 tokens, is in every conversation.

## Does it work?

Not proven yet. Two fixtures exist, `study-resume` and `study-save`, but only a pilot has run: subagent sessions on Claude Opus 5.5, not `make bench`, and no reviewer. On `study-save` every run with the skill passed and scored about 3.7 points above runs without it, just under the bar of 4, mostly because it recorded the level and a dated next review. On `study-resume` there was no gain: the seeded progress file already tells any agent what is due. See [the pilot evidence](../../evals/evidence/study-pilot/README.md).
