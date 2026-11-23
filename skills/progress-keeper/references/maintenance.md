# Progress Keeper: Maintenance

Read this file to prune, archive, resolve a conflict, toggle git tracking, or find PROGRESS.md. Project and user instructions override it.

## Prune and summarize

Run when the count of `## Done: <task-title>` entries exceeds `max-completed` (default 20).

1. Count the `## Done:` entries.
2. If the count is at most `max-completed`, stop.
3. Take the oldest entries beyond the limit. Done entries are newest first, so these are the last ones.
4. If `prune-to: summary` (default): replace each entry with one line under `## Archived`.
5. If `prune-to: delete`: remove each entry. Add nothing to Archived.
6. Keep `## Archived` at the bottom of the file. Create it if missing.

Archived line format:

```markdown
- <YYYY-MM-DD>: <task-title> - <one-line summary>
```

Use the completion date and the Summary line of the Done entry. Never prune the active task.

## Conflict resolution

Run when PROGRESS.md has an active task (`## Active: <task-title>`) that does not match the current work. This is SKILL.md rule 8. Rule 1a applies: only one active task may exist.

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
6. If (c): remove the old active section. Write the new active entry from `references/template.md`.

## Gitignore toggle

Read `git` in the config header. Default is `true`.

When `git: false`:

1. Check whether `.gitignore` has a `PROGRESS.md` line.
2. If not, append `PROGRESS.md`. Create `.gitignore` if it is missing.

When `git` changes from `false` to `true`:

1. Remove the `PROGRESS.md` line from `.gitignore`.
2. Leave all other lines unchanged.

## Discovery

- Default location is the project root: `./PROGRESS.md`.
- Look in the root of the working directory.
- If the file is missing, create it on the first tracked task. Start with the config header from `references/template.md`.
- In a monorepo, each sub-project may have its own `PROGRESS.md`. Use the one in the sub-project you work in.
