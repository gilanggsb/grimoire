# Contributing

Read [`AGENTS.md`](AGENTS.md) first. It holds the full rules for adding or changing a skill. This page covers the checks, git hooks, CI, and releases.

## Authoring checks

Run `./scripts/check-skills.sh` before you commit. It enforces:

- `SKILL.md` frontmatter parses as YAML (`scripts/check-frontmatter.py`, needs python3 with PyYAML; without it the check warns and skips, and CI fails). Quote a value that contains `: `.
- `SKILL.md` frontmatter `name` matches the folder name (1-64 chars of `a-z`, `0-9`, single hyphens). `description` is one line, at most 1024 characters, and contains "Use when" and "Not for".
- `metadata.version` is present in `X.Y.Z` form. Only the allowed frontmatter keys appear: `name`, `description`, `license`, `metadata.version`.
- Size caps: `SKILL.md` is at most 10,000 B and each file in `references/` is at most 8,000 B.
- Every reference file named in `SKILL.md` exists, and every file in `references/` is routed from `SKILL.md`.
- No symlinks inside a skill folder, `install.sh` init defaults match the docs, OpenCode commands match valid sub-commands, and a `<skill>/references/<file>` path in a `SKILL.md` names a file that exists in that skill.

A new skill or sub-command also needs a guide in [`docs/skills/`](docs/skills/). Use `make check` to run the checks and `make test-hooks` to run the hook tests.

## Git hooks

Enable hooks in a clone with `make hooks`. `install.sh` also enables them when run inside a clone.

- **pre-commit:** checks staged skill structure, version and changelog updates, token deltas, secrets, personal data, whitespace, conflict markers, and shell scripts when ShellCheck is available.
- **commit-msg:** requires a task or Conventional Commit subject, limits it to 72 characters, and requires a blank line before the body.
- **pre-push:** runs all skill checks and verifies that each skill version has a `CHANGELOG.md` entry.

`GRIMOIRE_MAX_DELTA_PCT` limits the growth of existing skill files (default: `10`, in percent). New reference files do not count toward it, because they load only at their own step. Each one still has the 8,000 B cap, and the total delta must be in `CHANGELOG.md`.

- In CI, the PR label `allow-large-delta` raises the limit to 25% for an intentional increase.
- To allow an intentional hygiene match, put `hygiene:allow` on the same added line.
- Bypass local checks only when necessary with `git commit --no-verify` or `git push --no-verify`.

## CI

CI (`.github/workflows/ci.yml`) runs on every PR and push to `development` and `main`:

- `make check` and `make test-hooks`.
- ShellCheck with `-S error`.
- On PRs: the version bump and `CHANGELOG.md` check against the base branch.
- PRs to `main` must come from `development`.

## Releases

The release workflow (`.github/workflows/release.yml`) uses one version for the whole repo. `scripts/release-version.sh` reads it from the top `## [X.Y.Z] - YYYY-MM-DD` heading in `CHANGELOG.md`. While the top heading is `## [Unreleased]`, no tag is made. The workflow runs only after CI passes on a push to `main`. It tags only the top heading, so versions such as `0.1.1` and `0.2.0` in `CHANGELOG.md` have no tag.

To release:

1. Rename the `## [Unreleased]` heading to the new version and date.
2. Merge to `main`.
3. When CI passes, the workflow creates the tag `vX.Y.Z` and a GitHub Release. That section of `CHANGELOG.md` is the release notes.

The latest tag is `v0.2.0`. While the version is 0.x, rules may change between minor versions. The per-skill `metadata.version` is separate from the repo version. Never create tags by hand.

Set branch protection on `main` and require the CI `check` job.
