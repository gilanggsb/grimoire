# Progress Templates

Copy the block you need. Replace every `<placeholder>`.

## Config header

Put at the very top of .grimoire/progress.md. Create it on first use.

```markdown
<!-- task-log
git: true
max-completed: 5
prune-to: summary
-->
```

## Active entry

One per file. Place it directly below the config header.

```markdown
## Active: <task-title>

**Started:** <YYYY-MM-DD HH:MM TZ>
**Goal:** <one line: what this task achieves>
**Plan:** <.grimoire/plans/ path, if a plan file exists>

### Steps

- [x] Step 1: <description>
- [ ] Step 2: <description> (current)
- [ ] Step 3: <description>

### Decisions

- <decision>: <rationale> (<YYYY-MM-DD>)

### Blockers

- <blocker or open question>

### Log

- <YYYY-MM-DD HH:MM>: <what was done, key command, result>
```

## Done entry

Place completed entries below the active entry, newest first. Max 3 lines per entry below the heading (Completed, Summary, one optional note).

```markdown
## Done: <task-title>

**Completed:** <YYYY-MM-DD HH:MM TZ> | **Started:** <YYYY-MM-DD>
**Summary:** <one-line summary of what was accomplished>

<optional: one key decision or finding>
```

## Archived entries

One section at the bottom of the file. One line per pruned task.

```markdown
## Archived

- <YYYY-MM-DD>: <task-title> - <one-line summary>
```

## Usage notes

- Copy the active template when you start a tracked task.
- Tick step checkboxes as work progresses. Mark the current step.
- Add a Decision for each non-obvious choice, with the reason.
- Update the file only at step boundaries: step done, decision made, blocker hit, or session end. Not after every command.
- Add a Log line only for a key command or notable result. Log max 10 lines. When exceeded, condense the oldest lines into one summary line.
- Do not list changed files. The diff shows them.
- On completion, convert the entry to the Done template and move it below the active section.
- Keep entries short. Agents read this file, and it costs tokens.
- Prune and conflict handling: see `references/task-log-maintenance.md`.
