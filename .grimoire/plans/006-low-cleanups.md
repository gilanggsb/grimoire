<!-- plan
status: done
phase: 1 of 1
-->
# Plan: Low-severity cleanups from the grimoire skill review

**Goal:** Cut duplicated rule text that loads on every use, and fix install.sh edge cases, so the skill is leaner and install is safer.
**Branch:** fix/review-fixes (continue)
**Approach:** Keep one canonical copy per rule, replace others with a short pointer or delete. Rejected: rewriting files wholesale (risk of rule drift).
**Assumptions:** settings.md/install.sh JSON duplication stays (check-skills checks parity). README hardcoded numbers stay but are updated with each bump (git hook already flags drift).
**Out of scope:** New features; README layout changes.
**Created:** 2026-12-01
**Updated:** 2026-12-01

## Tasks

All tasks: CODER = native.

### T1. Remove duplicated rule text in skill references

- Waits on: none
- Files: references/code-rules.md, task-log.md, code-rules-review-checklist.md, plan-execute.md, task-log-maintenance.md (edit)
- Rule:
  - code-rules.md Performance section: cut to one line; it restates MUST 9 and SHOULD.
  - Evidence rule: full text only in code-rules.md; task-log.md, review checklist, plan-execute.md point to it.
  - Config priority: keep in task-log-maintenance.md only; task-log.md points to it.
- Verify: check-skills passes; references total bytes go down; no rule meaning lost

### T2. Clarify settings schema version

- Waits on: none
- Files: skills/grimoire/references/settings.md, install.sh (edit)
- Rule: `"version": "0.1.0"` in grimoire-settings.json is a settings schema version, not the skill version. Document it in one short line in settings.md (or rename the key only if install.sh and readers stay compatible; prefer documenting). Keep install.sh and settings.md JSON in parity.
- Verify: check-skills parity check passes

### T3. Harden install.sh

- Waits on: T2 (same file)
- Files: install.sh (edit), README.md (edit only if install usage changes)
- Rule: repo_root derived from $0 breaks under `curl | bash` ($0 is "bash"); detect that case and fail with a clear message or use a safe fallback. `git pull ... || true` hides failures; print a warning instead of silencing.
- Verify: `bash -n install.sh` ok; `./install.sh` still links skills; piping through bash with no repo gives a clear message

### T4. Version bump and changelog

- Waits on: T1-T3
- Files: skills/grimoire/SKILL.md, CHANGELOG.md, README.md (size numbers)
- Rule: metadata.version 0.6.0 -> 0.6.1; CHANGELOG entry with byte, est. token, % delta; README size table updated from check-skills output.
- Verify: check-skills and git hooks pass
