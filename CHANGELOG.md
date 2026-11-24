# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Each skill has its own version in `metadata.version`.

## [Unreleased]

### Added

- `grimoire` 0.1.0: one umbrella skill with sub-commands `code-rules`, `task-log`, and `init`. The former `engineering-standards` and `progress-keeper` are merged in as `references/`. Size: 13496 -> 15204 B, delta +1708 B, est. 3374 -> 3801 tokens (+427, bytes/4), +12.7%.
- OpenCode `/grimoire` command (`opencode/commands/grimoire.md`), linked by `install.sh`.
- `install.sh --init [path]`: creates `.grimoire/grimoire-settings.json`. It rejects a path that does not exist.
- `scripts/check-skills.sh`: size and token table, and a check that `install.sh` init defaults match the documented task-log defaults.
- `AGENTS.md`: umbrella-skill exception and the rule to measure token cost (bytes, est. tokens, %) before adding content.
