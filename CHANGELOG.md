# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Each skill has its own version in `metadata.version`.

## [Unreleased]

### Added

- `engineering-standards` 0.1.0: MUST/SHOULD rules, reviewer checklist, edge-case checklist.
- `install.sh`: per-skill symlinks into `~/.agents/skills` and `~/.claude/skills`, with `--dry-run` and `--uninstall`.
- `scripts/check-skills.sh`: checks the authoring rules in `AGENTS.md`.
- `AGENTS.md`: rules for adding a skill.
- `AGENTS.md`: "Be token-aware" rules for skill authors.
- `scripts/check-skills.sh`: check that each reference file is at most 8,000 bytes.
- `progress-keeper` 0.1.0: task progress tracking, cross-session resume, auto-prune, per-repo PROGRESS.md.
- `scripts/check-skills.sh`: fail when SKILL.md names a reference file that does not exist.

### Changed

- `engineering-standards` 0.1.1: token trim. Roles section compressed to 4 short lines; filler removed. No rule changes.
- `progress-keeper` 0.1.1: rules renumbered 1-11 in order (no more 1a, rule 10 before 9).
- `progress-keeper` 0.2.0: token trim. Active Log max 10 lines (oldest condensed). Default `max-completed` 20 to 5. Done entries max 3 lines. Write only at step boundaries. Shorter description. Roles, rule 3 field list, and Configuration trimmed in SKILL.md; field docs moved to maintenance.md; header example only in the template.
