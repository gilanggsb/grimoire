# Installation

Grimoire is one folder of files per skill (`skills/grimoire`, and the separate `skills/grimoire-debug`, `skills/grimoire-perf`, `skills/grimoire-plan`, `skills/grimoire-refactor`, `skills/grimoire-security`, `skills/grimoire-study`, and `skills/grimoire-ui`). You link or copy each one into the folder where your agent looks for skills. Pick one of the three ways below.

## 1-liner quick install

Review the install script before you pipe it to Bash:

```sh
curl -fsSL https://raw.githubusercontent.com/gilanggsb/grimoire/development/install.sh
```

Then install the latest Grimoire release:

```sh
curl -fsSL https://raw.githubusercontent.com/gilanggsb/grimoire/development/install.sh | bash
```

A remote install finds the latest `vX.Y.Z` release and puts it in `~/.local/share/grimoire`. Then it links its skills into the agent folders.

- With git, the installer clones the repo and checks out the ref in detached mode. If no release tag exists, it uses the default branch and prints a warning.
- Without git, it downloads a tarball (needs `curl` and `tar`). With no release, it uses `development`.

The latest release is `v0.2.0`. `development` may have newer changes. To install the current `development` branch, use `--ref development`. To pin another tag or branch, pass `--ref` to Bash (or set `GRIMOIRE_REF`):

```sh
curl -fsSL https://raw.githubusercontent.com/gilanggsb/grimoire/development/install.sh | bash -s -- --ref development
# Equivalent: curl -fsSL https://raw.githubusercontent.com/gilanggsb/grimoire/development/install.sh | GRIMOIRE_REF=development bash
```

## Clone and symlink

Use this way if you want to read the files or contribute:

```sh
# 1. Clone the repository
git clone https://github.com/gilanggsb/grimoire.git
cd grimoire

# 2. Preview changes safely
./install.sh --dry-run

# 3. Link all skills into agent directories
./install.sh
```

To clean up the links later:

```sh
./install.sh --uninstall
```

Antigravity gets a real copy, not a link. `agy` 1.5.30 cannot read files through a symlink, so a link fails. The copy has a marker file, `.grimoire-source`, that names the source folder in this clone. Run `./install.sh` again after you pull an update, or the copy stays old. The installer replaces or removes a copy only when its marker names this clone. It prints `SKIP` for any other entry.

The installer runs `scripts/check-skills.sh` before it links anything. It never overwrites a file or link that points somewhere else. It prints `SKIP` and leaves it. Remove that entry first if you want this clone's skill. Stale links that point into this clone are cleaned up.

## Manual copy (no symlink)

You can also install without symlinks and without a local git repository. Copy the [`skills/grimoire`](../skills/grimoire) folder into your agent's skill path:

- Claude Code: `cp -r skills/grimoire ~/.claude/skills/`
- Codex and OpenCode: `cp -r skills/grimoire ~/.agents/skills/`
- Antigravity: `cp -r skills/grimoire ~/.gemini/config/skills/` (a real copy, never a link)

Copy `skills/grimoire-debug`, `skills/grimoire-perf`, `skills/grimoire-plan`, `skills/grimoire-refactor`, `skills/grimoire-security`, `skills/grimoire-study`, and `skills/grimoire-ui` the same way if you want them.

## Tested compatibility

Symlink discovery and command routing were checked on macOS. Antigravity is the exception: `agy` 1.5.30 cannot read through symlinks, so `./install.sh` copies the skill for it. The copy install was verified with `agy` 1.5.30.

| Tool | Skill path | Explicit call | Auto-trigger | Status |
|---|---|---|---|---|
| **Claude Code** (v2.1+) | `~/.claude/skills/grimoire` | `/grimoire <sub-command>` | Yes (via description) | Verified |
| **OpenCode** (v2.3+) | `~/.agents/skills/grimoire`<br>`~/.claude/skills/grimoire` | `/grimoire <sub-command>`<br>`@grimoire <sub-command>` | Yes (via description) | Verified |
| **Codex** (v0.163+) | `~/.agents/skills/grimoire` | `$grimoire <sub-command>`<br>`/skills` | Yes (via description) | Verified |
| **Antigravity** (v1.5.17+) | `~/.gemini/config/skills/grimoire`<br>`~/.agents/skills/grimoire` | `/grimoire <sub-command>` (per Antigravity docs, not yet verified here) | Yes (via description) | Verified with a copy (1.5.30); a symlink is not readable |

In OpenCode, the installer also links the command files `opencode/commands/grimoire.md`, `opencode/commands/grimoire-debug.md`, `opencode/commands/grimoire-perf.md`, `opencode/commands/grimoire-plan.md`, `opencode/commands/grimoire-refactor.md`, `opencode/commands/grimoire-security.md`, `opencode/commands/grimoire-study.md`, and `opencode/commands/grimoire-ui.md` into `~/.config/opencode/commands/`. This gives you slash command completion for `/grimoire`, `/grimoire-debug`, `/grimoire-perf`, `/grimoire-plan`, `/grimoire-refactor`, `/grimoire-security`, `/grimoire-study`, and `/grimoire-ui`.

## Which call in which tool

Grimoire starts on its own when your request matches its description, for example "plan this feature" or "fix this bug". You can also call a sub-command by name:

- Claude Code: `/grimoire code-rules`, `/grimoire-plan`, `/grimoire-ui`, `/grimoire-debug`, `/grimoire-perf`, and so on.
- OpenCode: `/grimoire code-rules` or `@grimoire code-rules`, `/grimoire-plan`, `/grimoire-ui`, `/grimoire-debug`, `/grimoire-perf`.
- Codex: `$grimoire code-rules`, `$grimoire-plan`, `$grimoire-ui`, `$grimoire-debug`, `$grimoire-perf`.
- Antigravity: `/grimoire code-rules`, `/grimoire-plan`, `/grimoire-ui`, `/grimoire-debug`, `/grimoire-perf`. The Antigravity IDE and CLI turn each skill into a slash command. See [If Antigravity skips the skill](#if-antigravity-skips-the-skill).

The sub-commands are `code-rules`, `task-log`, `self-learn`, and `init`. `/grimoire plan` and `/grimoire clean` are gone: use `/grimoire-plan` and `/grimoire-plan clean`. See the guides in [`docs/skills/`](skills/).

## Optional: a global rule

A skill starts only when the agent picks it from its description. A tool's own plan mode can win that choice, so the agent plans without Grimoire. A global rule is always loaded, so it does not depend on the description. Grimoire installs no rule for you. To add one, put these lines in your tool's global instructions file: `~/.claude/CLAUDE.md` (Claude Code), `~/.codex/AGENTS.md` (Codex), `~/.config/opencode/AGENTS.md` (OpenCode), or `~/.gemini/GEMINI.md` (Antigravity).

```markdown
## Grimoire
Before you plan a feature or a change over several areas, and when you enter plan mode, load the `grimoire-plan` skill and follow it. For other coding work, load the `grimoire` skill and follow its routing; use `grimoire-ui` for UI, `grimoire-debug` for a failure of unknown cause, `grimoire-perf` for slow code or growing memory, and `grimoire-refactor` for a refactor. Skip them for questions and non-code writing.
```

## If Antigravity skips the skill

Antigravity decides each turn, from the skill list and descriptions, whether to read a skill. It can skip Grimoire for these reasons:

- **No explicit call.** Plain words depend on the model. Type `/grimoire <sub-command>` when you need the skill.
- **An old session.** The CLI reads skills from disk when a conversation starts. A resumed conversation, such as one that a terminal multiplexer like herdr restarts with `agy --conversation <id>`, can keep the skill list it had. After `./install.sh`, run `/skills reload` in that session or start a new conversation.
- **A full skill budget.** User skills, custom subagents, workflows, and MCP tools share a budget of 20,000 tokens. When it is full, Antigravity cuts the largest items first to a name with no description. Grimoire's description is long, so it can lose its triggers first. Turn off MCP servers or skills you do not use. In the IDE, the Customizations menu in the agent panel shows the active skills.
- **The model skips it.** Some models ignore skill descriptions even in a new session. A global rule is always on and has its own budget, so it does not depend on the description. Add these lines to `~/.gemini/GEMINI.md`:

  ```markdown
  ## Grimoire
  To plan a feature or a change over several areas, or in Planning mode, read `~/.gemini/config/skills/grimoire-plan/SKILL.md` first. For other coding work (write, review, refactor, or debug code, or build UI), read `~/.gemini/config/skills/grimoire/SKILL.md` before the first step and follow its routing. For a refactor, read `~/.gemini/config/skills/grimoire-refactor/SKILL.md` instead. Skip them for questions and non-code writing.
  ```

- **A remote machine.** Skills installed only on your local machine are not available in remote sessions. Run `./install.sh` on the machine where `agy` runs.
