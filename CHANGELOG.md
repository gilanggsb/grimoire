# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Each skill has its own version in `metadata.version`.

## [Unreleased]

### Added

- `install.sh`: support remote one-liner execution (`curl -fsSL ... | bash`) with automatic clone/pull to `~/.local/share/grimoire` and tarball fallback for environments without `git`. Documented in `README.md`.
- Comprehensive public `README.md` redesign: detailed purpose & motivation, deep-dive into sub-skills (`code-rules`, `task-log`, `init`), proof of token efficiency & lazy router architecture, and cross-tool testing matrix.
- `grimoire` 0.2.1: move task-log tracking file from project root `PROGRESS.md` to `.grimoire/progress.md` with legacy migration discovery. Size: 16058 -> 16396 B, delta +338 B, est. 4014 -> 4099 tokens (+85, bytes/4), +2.1%.
- `grimoire` 0.2.0: integrate Andrej Karpathy's LLM coding guidelines into `code-rules` (caution over speed, explicit assumptions/push back in Planner, surgical scope & dead-code reporting in MUST 1, verifiable goals in MUST 6, loop until verified in MUST 11, anti-speculative abstraction & impossible-case handling in SHOULD, senior test in review checklist; MUST 10 limited to added dead code). Add `## References & Sources` to `README.md`. Size: 15204 -> 16058 B, delta +854 B, est. 3801 -> 4014 tokens (+213, bytes/4), +5.6%.
- `grimoire` 0.1.0: one umbrella skill with sub-commands `code-rules`, `task-log`, and `init`. The former `engineering-standards` and `progress-keeper` are merged in as `references/`. Size: 13496 -> 15204 B, delta +1708 B, est. 3374 -> 3801 tokens (+427, bytes/4), +12.7%.
- OpenCode `/grimoire` command (`opencode/commands/grimoire.md`), linked by `install.sh`.
- `install.sh --init [path]`: creates `.grimoire/grimoire-settings.json`. It rejects a path that does not exist.
- `scripts/check-skills.sh`: size and token table, and a check that `install.sh` init defaults match the documented task-log defaults.
- `AGENTS.md`: umbrella-skill exception and the rule to measure token cost (bytes, est. tokens, %) before adding content.
