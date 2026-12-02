# Task Log: Maintenance

Read this file to prune, archive, resolve a conflict, change config, or find .grimoire/progress.md.

## Config fields

Priority: user instructions > .grimoire/progress.md header > `.grimoire/grimoire-settings.json` (`skills.task-log`) > defaults. Header format is in `references/task-log-template.md`.

- `git`: `true` (default) means the file is committed. `false` means add `.grimoire/progress.md` to `.gitignore`.
- `max-completed`: default 5. Done entries kept before auto-prune.
- `prune-to`: `summary` (default) turns old entries into one-line summaries. `delete` removes them.

## Prune and summarize

Run when the count of `## Done: <task-title>` entries exceeds `max-completed` (default 5).

1. Count the `## Done:` entries.
2. If the count is at most `max-completed`, stop.
3. Take the oldest entries beyond the limit. Done entries are newest first, so these are the last ones.
4. If `prune-to: summary` (default): replace each entry with one line under `## Archived`.
5. If `prune-to: delete`: remove each entry. Add nothing to Archived.
6. Keep `## Archived` at the bottom of the file. Create it if missing. `## Archived` holds at most 25 lines; drop the oldest when adding a new one.

Archived line format:

```markdown
- <YYYY-MM-DD>: <task-title> - <one-line summary>
```

Use the completion date and the Summary line of the Done entry. Never prune the active task.

## Bound active details

Cap Decisions and Blockers at 5 lines. Before a 6th, drop the oldest resolved or superseded; otherwise merge or ask. Remove resolved blockers.

Set `Latest plan` to `<plan-id> (active)` at start and `<plan-id> (done)` at finish.

## Condense the active Log

Run when the active task Log has more than 10 lines. Replace the oldest lines with one summary line, so the Log keeps at most 10 lines. Keep decisions and blockers in their own sections.

## Conflict resolution

Run when .grimoire/progress.md has an active task (`## Active: <task-title>`) that does not match the current work. This is SKILL.md rule 9. Rule 2 applies: only one active task may exist.

1. Show the user the active task: title, started date, and current step.
2. Ask the user to choose one option:
   - (a) archive: archive it as abandoned and start fresh.
   - (b) continue: keep it and resume it.
   - (c) replace: discard it and write the new task in its place.
3. Wait for the answer. Never silently overwrite an active task.
4. If (a): remove the active section. Add one line under `## Archived`, marked abandoned:

```markdown
- <YYYY-MM-DD>: <task-title> - abandoned: <short reason or last step>
```

   Do not use `## Done:` for it. Done means completed.
5. If (b): follow the resume protocol in rule 1.
6. If (c): remove the old active section. Write the new active entry from `references/task-log-template.md`.

## Gitignore toggle

Read `git` in the config header. Default is `true`.

When `git: false`:

1. Check whether `.gitignore` has a `.grimoire/progress.md` line.
2. If not, append `.grimoire/progress.md`. Create `.gitignore` if it is missing.

When `git` changes from `false` to `true`:

1. Remove the `.grimoire/progress.md` line from `.gitignore`.
2. Leave all other lines unchanged.

## Discovery

- Default location is `.grimoire/progress.md` in the project root.
- If `.grimoire/` is missing, create it (`mkdir -p .grimoire`).
- Legacy migration: if `./PROGRESS.md` exists in the project root from an earlier setup, move it to `.grimoire/progress.md`.
- If `.grimoire/progress.md` is missing, create it on the first tracked task. Start with the config header from `references/task-log-template.md`.
- In a monorepo, each sub-project may have its own `.grimoire/progress.md`. Use the one in the sub-project you work in.
