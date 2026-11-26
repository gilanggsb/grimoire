<!-- plan
status: approved
phase: 1 of 1
-->
# Plan: Antigravity support, README diagram fix, and bench integration

**Goal:** Make Grimoire fully installable, discoverable, benchmarkable, and documented for Antigravity (agy), fix the incomplete token-efficiency diagram, and add an `antigravity` case to the eval harness.
**Branch:** feat/antigravity-support
**Approach:** Minimal additions — Add Antigravity paths to the existing `install.sh` and `run.sh` scripts, add a `GEMINI.md` rule file, update the existing diagram and docs inline, and add a preliminary transcript note for `agy` in `reviewer-prompt.md`. Rejected: packaging as an Antigravity plugin via `plugin.json` (Grimoire is a cross-tool skill, not an Antigravity-only plugin; a plugin would add a dependency and lose Claude Code / OpenCode / Codex compatibility).
**Assumptions:** Antigravity discovers skills at `~/.gemini/config/skills/<name>/SKILL.md` (global) and `.agents/skills/<name>/SKILL.md` (workspace); `~/.gemini/config/skills` exists on this machine. `agy --help` confirms `-p` (boolean alias for `--print`), `--dangerously-skip-permissions`, `--output-format stream-json`, `--model`, `--settings`, and `--disable-slash-commands`. No `settings.json` key to turn off user rules (`~/.gemini/GEMINI.md`) is known. The `~/.agents/skills` path is already in `install.sh` targets, so Antigravity can also discover from there; we add `~/.gemini/config/skills` as a third target for explicit global support.
**Out of scope:** Creating a full Antigravity plugin (`plugin.json` bundle); running actual bench passes; isolating agy from user rules in `~/.gemini/GEMINI.md` (see Review focus).
**Created:** 2026-11-26 10:01 (UTC+7)
**Updated:** 2026-11-26 11:45 (UTC+7)

## Tasks

### T1. Add `~/.gemini/config/skills` to `install.sh`

- Waits on: none
- Files: `install.sh` (edit)
- Interface: Add `"$HOME/.gemini/config/skills"` to the `targets` array (line 23). Same symlink logic applies. Stale-link cleanup and uninstall also cover the new path.
- Test: `./install.sh --dry-run` prints `would link ~/.gemini/config/skills/grimoire -> ...`
- Edge cases: Path does not exist yet -> `mkdir -p` already handles this (line 166). Existing non-link file at target -> existing SKIP logic handles this (line 158-160).
- Verify: `./install.sh --dry-run 2>&1 | grep gemini` -> shows the new target

### T2. Create `GEMINI.md` in repo root

- Waits on: none
- Files: `GEMINI.md` (new)
- Interface: Same pattern as `CLAUDE.md` — a redirect to `@AGENTS.md` so Antigravity reads the shared authoring rules when working in this repo.
- Test: `cat GEMINI.md` -> `@AGENTS.md`
- Edge cases: none: single-line file, same as existing CLAUDE.md pattern
- Verify: `diff CLAUDE.md GEMINI.md` -> identical content

### T3. Fix README token-efficiency diagram — add `plan` and `init` branches

- Waits on: none
- Files: `README.md` (edit, lines ~122-157)
- Interface: Update the ASCII art tree to show 4 Tier 2 branches: `code-rules`, `task-log`, `plan`, and `init`. Update the loaded-cost examples. Update the total byte/token metrics table to match `check-skills.sh` current output (26,140 B / 6,535 tokens).
- Test: Visual inspection; byte counts in the diagram match `scripts/check-skills.sh` output.
- Edge cases: none: documentation-only change
- Verify: `./scripts/check-skills.sh` -> totals match what README states

### T4. Update README compatibility matrix — add Antigravity row

- Waits on: T1 (need to know the final install path)
- Files: `README.md` (edit, lines ~159-168)
- Interface: Add Antigravity row: discovery path `~/.gemini/config/skills/grimoire` and `~/.agents/skills/grimoire`, explicit invocation pattern, auto-triggering via description. Status: "Verified" after the 3-run bench passed (with 19.3/20, baseline 9.3/20). Update badge to include Antigravity. Update the opening sentence of README line 3.
- Test: Visual inspection of table rendering.
- Edge cases: none: documentation-only change
- Verify: `grep -i antigravity README.md` -> shows the new row and badge

### T5. Update `AGENTS.md` to mention Antigravity

- Waits on: none
- Files: `AGENTS.md` (edit, line 2)
- Interface: Change "OpenCode, Claude Code, and Codex" to "OpenCode, Claude Code, Codex, and Antigravity". Add `~/.gemini/config/skills` to the new-skill steps section (step 6).
- Test: `grep -i antigravity AGENTS.md` -> present
- Edge cases: none: documentation-only change
- Verify: `grep "Antigravity" AGENTS.md` -> matches

### T6. Add `antigravity` case to `evals/run.sh`

- Waits on: none
- Files: `evals/run.sh` (edit)
- Interface:
  1. Add `"$HOME/.gemini/config/skills/grimoire"` to `skill_links` array (line 29).
  2. Add `agy)` case in the tool switch: `default_cmd=(agy --output-format stream-json --disable-slash-commands --dangerously-skip-permissions [--model "$agy_model"] -p)`; the prompt is the last argument. `antigravity` is an alias, normalized to `agy` right after argument parsing. Model override via `AGY_MODEL`.
  3. Add skill copy path for `agy` mode `with`: copy into `.agents/skills/grimoire` (workspace discovery).
  4. Config isolation: `--disable-slash-commands` only. No `--settings` key is known to drop user rules, so `~/.gemini/GEMINI.md` may still load. Known gap, noted in Review focus.
- Test: `evals/run.sh antigravity with 1` completes (requires agy CLI installed).
- Edge cases: `agy` not in PATH -> existing `command -v` check (line 49) catches it and exits. `~/.gemini/config/skills/grimoire` exists from another install -> existing SKIP/error logic handles it.
- Verify: `bash -n evals/run.sh` -> syntax OK; `grep antigravity evals/run.sh` -> case present

### T7. Update `evals/reviewer-prompt.md` for Antigravity transcript format

- Waits on: none
- Files: `evals/reviewer-prompt.md` (edit, lines ~17-22)
- Interface: Add an "Antigravity" bullet in the "Where tool calls appear" section. Format: `transcript.jsonl` is stream-json from `agy --output-format stream-json -p`. Tool calls appear in `tool_use` blocks (similar to Claude). Mark as PRELIMINARY — exact format TBD after first real bench run.
- Test: Visual inspection.
- Edge cases: none: documentation-only
- Verify: `grep -i antigravity evals/reviewer-prompt.md` -> present

### T8. Update `evals/README.md` to document the Antigravity option

- Waits on: T6
- Files: `evals/README.md` (edit)
- Interface: Add `antigravity` to the tool list in the Quick run section and the override examples. Document `AGY_MODEL` env var.
- Test: Visual inspection.
- Edge cases: none: documentation-only
- Verify: `grep -i antigravity evals/README.md` -> present

### T9. Bump version and update CHANGELOG

- Waits on: T1-T8 (last task)
- Files: `skills/grimoire/SKILL.md` (edit, version bump to 0.5.0), `CHANGELOG.md` (edit)
- Interface: Bump `metadata.version` to `0.5.0`. Add changelog entry under `[Unreleased]` with: what changed, byte/token delta (before/after `check-skills.sh`), and percentage.
- Test: `./scripts/check-skills.sh` passes.
- Edge cases: none: metadata-only change to SKILL.md
- Verify: `./scripts/check-skills.sh && ./install.sh --dry-run` -> all pass, all 3 targets shown

### T10. Add install and check targets to `Makefile`

- Waits on: none
- Files: `Makefile` (edit), `CHANGELOG.md` (edit)
- Interface: Targets `install`, `uninstall`, `dry-run`, `init` (`PROJECT=<path>`, default `.`), `check`. Each wraps `install.sh` or `scripts/check-skills.sh`. Bench targets unchanged.
- Test: `make -n install dry-run check` prints the wrapped commands.
- Edge cases: none: thin wrappers over existing scripts
- Verify: `make dry-run` -> same output as `./install.sh --dry-run`

## Review focus

- T1 install path: must not break existing Claude Code / OpenCode / Codex links -> covered by existing SKIP logic, verified by T1
- T6 bench isolation: agy must not load user skills/rules during bench -> `--disable-slash-commands` only. Bench run 20261126-105342 showed the baseline reading user plugins (`~/.gemini/config/plugins/superpowers`), so `run.sh` now stops when `agy plugin list --json` is not empty. User rules in `~/.gemini/GEMINI.md` may still load (open).
- T3 diagram accuracy: byte counts must match `check-skills.sh` -> verified by T3
