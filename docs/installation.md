# Installation

Grimoire is one folder of files per skill (`skills/grimoire`, and the separate `skills/grimoire-refactor`). You link or copy each one into the folder where your agent looks for skills. Pick one of the three ways below.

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

The latest release is `v0.1.0`. It is older than `development`: it has an older `grimoire` skill and no `grimoire-refactor`. To install the current `development` branch, use `--ref development`. To pin another tag or branch, pass `--ref` to Bash (or set `GRIMOIRE_REF`):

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

Copy `skills/grimoire-refactor` the same way if you want it.

## Tested compatibility

Symlink discovery and command routing were checked on macOS. Antigravity is the exception: `agy` 1.5.30 cannot read through symlinks, so `./install.sh` copies the skill for it. The copy install was verified with `agy` 1.5.30.

| Tool | Skill path | Explicit call | Auto-trigger | Status |
|---|---|---|---|---|
| **Claude Code** (v2.1+) | `~/.claude/skills/grimoire` | `/grimoire <sub-command>` | Yes (via description) | Verified |
| **OpenCode** (v2.3+) | `~/.agents/skills/grimoire`<br>`~/.claude/skills/grimoire` | `/grimoire <sub-command>`<br>`@grimoire <sub-command>` | Yes (via description) | Verified |
| **Codex** (v0.163+) | `~/.agents/skills/grimoire` | `$grimoire <sub-command>`<br>`/skills` | Yes (via description) | Verified |
| **Antigravity** (v1.5.17+) | `~/.gemini/config/skills/grimoire`<br>`~/.agents/skills/grimoire` | Auto-trigger only | Yes (via description) | Verified with a copy (1.5.30); a symlink is not readable |

In OpenCode, the installer also links the command files `opencode/commands/grimoire.md` and `opencode/commands/grimoire-refactor.md` into `~/.config/opencode/commands/`. This gives you slash command completion for `/grimoire` and `/grimoire-refactor`.

## Which call in which tool

Grimoire starts on its own when your request matches its description, for example "plan this feature" or "fix this bug". You can also call a sub-command by name:

- Claude Code: `/grimoire plan`, `/grimoire debug`, and so on.
- OpenCode: `/grimoire plan` or `@grimoire plan`.
- Codex: `$grimoire plan`.
- Antigravity: no explicit call. Describe the job and the skill loads from its description.

The sub-commands are `code-rules`, `task-log`, `self-learn`, `init`, `debug`, `plan`, `ui-design`, `clean`, and `security-audit`. See the guides in [`docs/skills/`](skills/).
