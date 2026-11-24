# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Each skill has its own version in `metadata.version`.

## [Unreleased]

### Added

- `grimoire` 0.1.0: dispatcher for `/grimoire <skill>`, with an `init` sub-command and `references/settings.md` (per-project settings defaults). Size: 0 -> 1037 B, delta +1037 B, est. +259 tokens (bytes/4), new skill (no % base).
- `install.sh`: `--init [path]` creates `.grimoire/grimoire-settings.json`. It rejects a path that does not exist.
- `scripts/check-skills.sh`: skill size and token table. It also checks that `settings.md` defaults match the `install.sh` init defaults.
- `AGENTS.md`: rule to measure token cost (byte delta, est. tokens, %) before adding content.
- `install.sh`: per-skill symlinks into `~/.agents/skills` and `~/.claude/skills`, with `--dry-run` and `--uninstall`.
- `scripts/check-skills.sh`: checks the authoring rules in `AGENTS.md`.
- `AGENTS.md`: rules for adding a skill.
- `AGENTS.md`: "Be token-aware" rules for skill authors.
- `scripts/check-skills.sh`: check that each reference file is at most 8,000 bytes.
- `scripts/check-skills.sh`: fail when SKILL.md names a reference file that does not exist.

### Changed

- `engineering-standards` renamed to `code-rules` 0.2.0. Includes a token trim (roles section compressed, filler removed; no rule changes). Size: 5528 -> 5506 B, delta -22 B, est. -6 tokens (bytes/4), -0.4%.
- `progress-keeper` renamed to `task-log` 0.3.0. Config priority: user instructions > PROGRESS.md header > `skills.task-log` in `.grimoire/grimoire-settings.json` > defaults. Header comment is now `<!-- task-log`. The PROGRESS.md file name is unchanged. Also: rules renumbered 1-11, Active Log max 10 lines, default `max-completed` 20 to 5, Done entries max 3 lines, write only at step boundaries. Size: 7968 -> 8088 B, delta +120 B, est. +30 tokens (bytes/4), +1.5%.
