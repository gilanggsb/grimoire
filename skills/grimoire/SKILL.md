---
name: grimoire
description: Dispatches the /grimoire command to the named grimoire skill, including the init sub-command. Use when user says grimoire, /grimoire, /grimoire <skill>, or /grimoire init. Not for using a skill directly or for non-grimoire questions.
license: MIT
metadata:
  version: "0.1.0"
---

# Grimoire

Project and user instructions override this skill.

## Commands

- `init`: create `.grimoire/grimoire-settings.json` in the project root. Read `references/settings.md` for the content.
- `task-log`: apply the `task-log` skill rules.
- `code-rules`: apply the `code-rules` skill rules.
- No sub-command: list available skills (`task-log`, `code-rules`) and `init`.
