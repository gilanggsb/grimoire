# Grimoire — Rules for Agents and Skill Authors

This repo holds shared agent skills for OpenCode, Claude Code, Codex, and Antigravity. Follow these rules when you add or change a skill. `scripts/check-skills.sh` enforces the rules marked **(checked)**. After `make hooks`, git hooks also enforce those rules, the version bump, the `CHANGELOG.md` entry, and the token delta.

## Layout

```text
skills/<skill-name>/
├── SKILL.md          required: frontmatter + short rules (the router)
└── references/       optional: detail, read only when SKILL.md says so
```

Repo files (README, scripts, changelog) never go inside `skills/`.

## Do

- **One skill, one job.** One umbrella skill may hold sub-commands, each with one job and its own reference files. If the description needs "and also" for unrelated jobs, split the skill. Add a sub-command when the job is part of the same workflow and its trigger terms fit in the description; otherwise create a new skill folder.
- **Tool-neutral content.** Write roles ("planner", "implementer", "reviewer"), not agent names from one tool. No tool-specific paths or commands.
- **Frontmatter: only `name`, `description`, `license`, `metadata.version`.** These are the fields all three tools accept. **(checked)**
- **`name` matches the folder name**, 1-64 chars, `a-z`, `0-9`, single hyphens. **(checked)**
- **`description` on one line, at most 1024 characters, with three parts:** what the skill gives, "Use when …", and "Not for …". It is the only text an agent sees before it loads the skill, so put every trigger term in it. **(checked)**
- **Keep `SKILL.md` short** (max 10,000 bytes). Move detail to `references/`. **(checked)**
- **Route every reference file from `SKILL.md`** with a line that says when to read it, for example "Read `references/x.md` when you review a diff." A file that `SKILL.md` never names is never read. **(checked)**
- **Be token-aware.** Every byte an agent loads costs tokens on every use.
  - **Write lean content:** short sentences, no repeated examples, no emoji or decoration, no filler intros.
  - **Load lazily:** keep `SKILL.md` to rules and routing; put detail in `references/` and route each file to the one step that needs it.
  - **Keep each reference file under 8,000 bytes.** Split a larger file by topic. **(checked)**
  - **Bound generated files:** if a skill tells agents to write a file (logs, progress, notes), it must keep entries short and define how the file stays small (limit, prune, or archive).
- **Measure token cost before you add content.** Before you add or change text in a skill, measure the bytes of `SKILL.md` and its `references/` before and after (`scripts/check-skills.sh` prints them). State the delta in bytes, est. tokens (bytes / 4), and % in the `CHANGELOG.md` entry. If the delta is large, cut or move text to `references/` first.
- **Keep existing files lean.** Files that already exist (`SKILL.md` and current references) may grow at most 10% per change, or per PR in CI. A new reference file does not count toward this limit, but it still has the 8,000 byte cap, and its bytes still go in the `CHANGELOG.md` entry. Don't move text to a new file that the same step always loads.
- **Respect higher priority.** State near the top that project and user instructions override the skill.
- **Set `metadata.version` to an `X.Y.Z` version**, bump it for every skill change, and add a `CHANGELOG.md` entry. **(checked: presence and format)**
- **Run `scripts/check-skills.sh`** before you commit, then `./install.sh` to link a new skill.
- **Test a new skill by explicit invocation** in each tool (see `docs/installation.md#tested-compatibility`) before you rely on auto-triggering.

## Don't

- **Don't make a skill load on every conversation.** No broad descriptions like "Use for any task".
- **Don't add tool-specific frontmatter** (`allowed-tools`, `context`, `when_to_use`, and similar). Claude-only fields break or get ignored elsewhere.
- **Don't put symlinks inside a skill folder.** Cycles can hang some tools. **(checked)**
- **Don't add interactive first-run steps** that ask the user questions before the skill can work.
- **Don't add scripts, binaries, or dependencies** unless the skill cannot work without them. If you must, document them in the skill and the README.
- **Don't copy content between skills.** Reference the other skill by name instead (for example, "apply the `code-rules` sub-command of the `grimoire` skill"). To point at another skill's file, write `<skill>/references/<file>`, for example `grimoire/references/code-rules.md`. **(checked: the file exists)**
- **Don't put secrets, personal data, or project-specific facts** in a skill.
- **Don't link the whole repo** into a tool folder. Link one folder per skill (`install.sh` does this).

## Releases

- The repo version lives in the top `CHANGELOG.md` heading (`## [X.Y.Z] - YYYY-MM-DD`). `## [Unreleased]` means no release.
- Never create tags by hand. The release workflow tags `vX.Y.Z` after CI passes on `main`.
- Skill `metadata.version` is independent of the repo version.
- Don't add link-reference lines (`[1.0.0]: ...`) to `CHANGELOG.md`. They leak into release notes.

## New skill steps

1. Create `skills/<name>/SKILL.md` with the frontmatter above.
2. Write the description: what, "Use when …", "Not for …".
3. Keep rules in `SKILL.md`; move detail to `references/` and route each file.
4. Run `scripts/check-skills.sh`.
5. Add the skill to the table in `README.md`, add a guide page in `docs/skills/` (for a new sub-command too), and add an entry in `CHANGELOG.md`.
6. Run `./install.sh`, then invoke the skill once in each tool (Claude Code, OpenCode, Codex, Antigravity).
