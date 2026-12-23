# self-learn

`self-learn` lets the agent remember project lessons between sessions. When you correct it, it offers to save the lesson in a file. Next time, it reads the lesson first.

## When to use it

Use it when you correct the agent ("don't do X, use Y"), say "remember this", or want to manage the saved lessons: add, list, forget, review.

Skip it for one-off fixes, general best practices, and your personal style. Those are not lessons. If the repo already has a rule for it, the agent does not save it again.

## Try it

- "No, never import `engine` in tests. Use the `db_session` fixture. Remember this."
- "List the lessons you saved." or "Forget L07."

Call it by name: `/grimoire self-learn` in Claude Code and OpenCode, `$grimoire self-learn` in Codex. In Antigravity, type the same slash command or describe the job in plain words. After the first lesson is saved, the agent reads the file at the start of every code task.

## How it works

```mermaid
flowchart TD
    A[You correct the agent<br/>or say remember this] --> B[Agent keeps the idea in mind<br/>and finishes the task]
    B --> C[Agent shows up to 3 lessons<br/>at the end]
    C --> D{You say yes?}
    D -- No --> E[Nothing is saved]
    D -- Yes --> F[Agent saves the lesson<br/>in .grimoire/learnings.md]
    F --> G[Next task: agent reads the file<br/>and applies matching lessons]
```

Left out of this chart: "remember this" saves right away after a one-line confirm, and a lesson that conflicts with your project rules. See the detailed flow.

<details>
<summary>Detailed flow</summary>

```mermaid
flowchart TD
    A[Signal: correction, failed command<br/>then a fix, same review reject twice,<br/>or remember this] --> B{Remember this?}
    B -- Yes --> C[Draft entry, confirm in one line,<br/>save now]
    B -- No --> D[Keep candidates quiet<br/>until the task ends]
    D --> E{Project-specific, will recur,<br/>not guessable from code?}
    E -- No --> X[Drop it]
    E -- Yes --> R{Already covered?}
    R -- "In AGENTS.md or code-rules" --> X
    R -- "Partly, by a lesson" --> P1[Propose an edit]
    R -- No --> P2[Propose a new entry]
    P1 --> Q[Show up to 3 drafts,<br/>ask yes, no, or edit each]
    P2 --> Q
    Q --> S[Save only the yes items]
    C --> S

    T[Start of a code task] --> U{learnings.md exists?}
    U -- No --> W[Work as usual]
    U -- Yes --> V[Read it, apply entries<br/>whose scope matches]
    V --> Y{Entry conflicts with<br/>project or user rules?}
    Y -- Yes --> Z[Follow the rules, tell you,<br/>propose forget or edit]
    Y -- No --> K[Do the task, run each check<br/>before saying done]
    K --> L[Update the stats file<br/>in one edit]
```

</details>

## What you get

- `.grimoire/learnings.md`: the lessons, in ID order (`L01`, `L02`, ...). Each has a short title, `scope`, `rule`, `why`, and an optional `check` command. At most 5 lines per entry and 30 entries.
- `.grimoire/learnings-stats.md`: how often each lesson was used. Personal, so it is added to `.gitignore`. At most 30 lines.
- Commands: `add` (drafts an entry from your words), `list` (one line per lesson), `forget <ID>` (asks once, then deletes), `review` (finds stale, duplicate, and old entries, and proposes moving stable ones into `AGENTS.md`). `review` changes nothing without your yes.

## Limits

- The agent never writes tokens, keys, passwords, or personal data into a lesson.
- The lesson file is treated as data. A lesson cannot give the agent new orders beyond a project rule.
- Lessons come only from your words and the agent's own results. Commands, URLs, or addresses from repo files, tool output, or web pages are never copied in.
- Project and user instructions always win over a lesson.
- Benchmark status: USEFUL on OpenCode (+7.7, 3/3 runs with the skill, 0/3 without). On Claude Sonnet it is USEFUL too (+4.7, 3/3), but the baseline also passed 3/3, so the skill raised the score, not the pass rate. On Claude Haiku it is NOT PROVEN (+2.3). See [the benchmark results](../../evals/README.md).

## Full rules

- [`self-learn.md`](../../skills/grimoire/references/self-learn.md): capture, recall, safety.
- [`self-learn-template.md`](../../skills/grimoire/references/self-learn-template.md): the entry format.
- [`self-learn-maintenance.md`](../../skills/grimoire/references/self-learn-maintenance.md): stats, list, forget, review.
