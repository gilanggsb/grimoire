<!-- plan
status: in-progress
phase: 1 of 1
-->
# Plan: Install a real copy of the skill for Antigravity

_Run or resume: read `references/plan-execute.md`._

**Goal:** Antigravity (`agy`) can read every `grimoire` reference file after `./install.sh`.
**Branch:** fix/agy-copy-install
**Commits:** one per task on this branch (`T<n>: <summary>`), no push
**Cause:** `agy` 1.5.30 resolves symlinks before its permission check and denies the result ("hardcoded system protection boundary rule"). Probes on 2026-12-14: a real folder in `~/.gemini/config/skills` was readable; a symlink to this repo and a symlink to a temp folder were both denied. Running `agy` inside this repo did not help.
**Approach:** `install.sh` copies the skill for the Antigravity target only. Other tools keep symlinks. Rejected: an allow rule in the `agy` settings (the rule is hardcoded, and it would widen access); moving the repo (any symlink target is denied).
**Trade-off:** the copy goes stale after `git pull` until `./install.sh` runs again.
**Out of scope:** skill text, `~/.agents/skills` (Codex and OpenCode need that link), automatic refresh by git hook.
**Security:** the installer replaces and deletes a folder in the home directory. It may do so only when the ownership marker names this repo, or when the entry is a link to this repo.
**Created:** 2026-12-14 (WIB)

## T1: Rename case-colliding evidence files

- CODER: native
- Files: `evals/evidence/ui-audit2/**/review.md` (22 files), and any text that names them
- Why: `bd00e59` tracks both `REVIEW.md` (agent output) and `review.md` (grader verdict) in each run folder. macOS keeps only one, so the tree is always dirty.
- Do: rename `review.md` to `verdict.md` in the git index; restore `REVIEW.md` from HEAD.
- AC1: `git ls-files | tr A-Z a-z | sort | uniq -d` prints nothing.
- AC2: both blobs of each pair are unchanged, and `git status` shows no modified tracked file after the commit.

## T2: Copy mode for Antigravity in install.sh

- CODER: native
- Files: `install.sh`, `docs/installation.md`, `CHANGELOG.md`
- AC1: a link to this repo at `~/.gemini/config/skills/grimoire` is replaced by a real folder with a marker file that names the source path.
- AC2: a second run prints `ok` and changes nothing. After a source file changes or is removed, a run refreshes the copy.
- AC3: an entry with no marker, or a marker from another clone, prints `SKIP` and stays untouched.
- AC4: `--dry-run` changes nothing. `--uninstall` and stale cleanup remove only copies whose marker names this repo.
- AC5: Claude Code, Codex, and OpenCode targets stay symlinks.
- AC6: docs say that Antigravity gets a copy, why, and to run `./install.sh` again after an update. The changelog has an entry under `[Unreleased]` with a 0 B skill delta.
- Verify: run AC1-AC5 with a temporary `HOME`; `shellcheck install.sh`; `scripts/check-skills.sh`; `scripts/test-hooks.sh`.

## T3: Check on the real machine

- CODER: native (no file changes)
- Do: run `./install.sh`, then run `agy` from a folder outside this repo with a plain `ui-design` request.
- AC1: `agy` reads `ui-design.md`, `ui-design-rules.md`, and `ui-design-template.md` with no permission error.
- AC2: report which path `agy` used. If it picks the `~/.agents/skills` link, stop and ask.
