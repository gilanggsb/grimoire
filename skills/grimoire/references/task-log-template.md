# Progress Templates

Copy the block you need. Replace every `<placeholder>`.

## Config header

Place `Latest plan` below the config comment.

```markdown
<!-- task-log
git: true
max-completed: 5
prune-to: summary
-->
Latest plan: <plan-id> (<status>)
```

## Active entry

One per file. Place it directly below the config header.

```markdown
## Active: <task-title>

**Started:** <YYYY-MM-DD HH:MM TZ>
**Goal:** <one line: what this task achieves>
**Plan:** <.grimoire/plans/ path> (only with a plan file)
**Next:** first open task in the plan (only with a plan file)

### Steps (omit with a plan file)

- [x] Step 1: <description>
- [ ] Step 2: <description> (current)
- [ ] Step 3: <description>

### Spec (open steps; omit when a plan file holds it)

- Step <n>: <user requirement, exact values in the user's words>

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

One section at the bottom of the file. Cap and line format: see `references/task-log-maintenance.md`.

## Usage notes

- Tick step checkboxes and mark the current step. With a plan file, tick only the plan; `Next` stays as written.
- Record non-obvious decisions with reasons.
