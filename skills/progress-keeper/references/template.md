# PROGRESS.md Templates

Copy the block you need. Replace every `<placeholder>`.

## Config header

Put at the very top of PROGRESS.md. Create it on first use.

```markdown
<!-- progress-keeper
git: true
max-completed: 20
prune-to: summary
-->
```

## Active entry

One per file. Place it directly below the config header.

```markdown
## Active: <task-title>

**Started:** <YYYY-MM-DD HH:MM TZ>
**Goal:** <one line: what this task achieves>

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

Place completed entries below the active entry, newest first.

```markdown
## Done: <task-title>

**Completed:** <YYYY-MM-DD HH:MM TZ> | **Started:** <YYYY-MM-DD>
**Summary:** <one-line summary of what was accomplished>

<optional: key decisions or findings, one line each>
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
- Add a Log line for each key command or notable result.
- Do not list changed files. The diff shows them.
- On completion, convert the entry to the Done template and move it below the active section.
- Keep entries short. Agents read this file, and it costs tokens.
- Prune and conflict handling: see `references/maintenance.md`.
