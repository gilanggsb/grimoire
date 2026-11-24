# Grimoire

Shared agent skills for **OpenCode**, **Claude Code**, and **Codex**. One source folder per skill, linked into each tool, loaded only when a task needs it.

## Skills

| Skill | What it gives | Version |
|---|---|---|
| [`grimoire`](skills/grimoire/SKILL.md) | One umbrella skill with sub-commands `code-rules` (coding rules, reviewer and edge-case checklists), `task-log` (progress tracking and cross-session resume via .grimoire/progress.md), and `init` (per-project settings). | 0.2.1 |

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

It also links the OpenCode `/grimoire` command (`opencode/commands/grimoire.md`) into `~/.config/opencode/commands/`.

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

Pick a sub-command: `code-rules`, `task-log`, or `init`.

| Tool | Command |
|---|---|
| Claude Code | `/grimoire <sub-command>` |
| Codex | `$grimoire <sub-command>` or `/skills` |
| OpenCode | `/grimoire <sub-command>` (custom command that `install.sh` installs into `~/.config/opencode/commands/`) or `@grimoire <sub-command>` |

Auto-trigger still works: agents load `grimoire` on their own when the task matches its description.

## Tested

Symlinked skills were discovered and loaded in all three tools on macOS (2026-11-23: opencode 2.3.2, Claude Code 2.1.311, codex-cli 0.163.0). Not tested: Linux, Windows (OpenCode ignores symlinked skills on Windows), and auto-triggering by description.

## Add a skill

Read [`AGENTS.md`](AGENTS.md) first. It has the layout, the do's and don'ts, and the steps.

## References & Sources

- **`code-rules`** adapts [Andrej Karpathy's notes on LLM coding pitfalls](https://x.com/karpathy/status/2015883857489522876) (via [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills)): hidden assumptions, overcomplication, unrequested edits, unverified completion.

## License

MIT. See [`LICENSE`](LICENSE).
