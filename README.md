# Grimoire

Shared agent skills for **OpenCode**, **Claude Code**, and **Codex**. One source folder per skill, linked into each tool, loaded only when a task needs it.

## Skills

| Skill | What it gives | Version |
|---|---|---|
| [`grimoire`](skills/grimoire/SKILL.md) | Skill dispatcher for `/grimoire <skill-name>` invocation. | 0.1.0 |
| [`code-rules`](skills/code-rules/SKILL.md) | MUST/SHOULD coding rules, a reviewer checklist, and an edge-case planning checklist. | 0.2.0 |
| [`task-log`](skills/task-log/SKILL.md) | Task progress tracking and cross-session resume via per-repo PROGRESS.md, with auto-prune and configurable persistence. | 0.3.0 |

## Install

```sh
./install.sh --dry-run   # show what would change
./install.sh             # link every skill
./install.sh --uninstall # remove only links that point into this repo
```

`install.sh` runs `scripts/check-skills.sh` first, then links each `skills/<name>/` folder into:

| Folder | Read by |
|---|---|
| `~/.agents/skills/` | Codex, OpenCode |
| `~/.claude/skills/` | Claude Code, OpenCode |

It never overwrites an existing file or folder with the same name; it prints `SKIP` instead.

OpenCode reads both folders but lists a skill once (checked on macOS with opencode 2.3.2).

## Project setup

Initialize per-project settings for skills in your project root:

```sh
./install.sh --init           # init in current directory
./install.sh --init /path     # init in specified project root
```

Or from inside an agent session: `/grimoire init`. This works in any project; the skill creates the file from `skills/grimoire/references/settings.md`, without `install.sh`.

This creates `.grimoire/grimoire-settings.json` with skill defaults. If the file already exists, it prints the current settings without changing them.

## Use a skill explicitly

Skills can be invoked via the `grimoire` dispatcher or directly:

| Tool | Via Grimoire | Direct |
|---|---|---|
| Claude Code | `/grimoire <skill>` | `/<skill>` |
| Codex | `$grimoire <skill>` | `$<skill>` or `/skills` |
| OpenCode | `@grimoire <skill>` | `@<skill>`, or call `skill` tool |

Agents also load a skill on their own when the task matches its description.

## Tested

Symlinked skills were discovered and loaded in all three tools on macOS (2026-11-23: opencode 2.3.2, Claude Code 2.1.311, codex-cli 0.163.0). Not tested: Linux, Windows (OpenCode ignores symlinked skills on Windows), and auto-triggering by description.

## Add a skill

Read [`AGENTS.md`](AGENTS.md) first. It has the layout, the do's and don'ts, and the steps.

## License

MIT. See [`LICENSE`](LICENSE).
