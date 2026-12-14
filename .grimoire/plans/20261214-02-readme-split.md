<!-- plan
status: in-progress
phase: 1 of 1
-->
# Plan: Split README into a short landing page and docs per sub-command

_Run or resume: read `references/plan-execute.md`._

**Goal:** A developer who already uses an AI agent understands Grimoire in 1-2 minutes, installs it, and tries one command. A beginner still gets the main idea.
**Branch:** docs/readme-split
**Commits:** one per task on this branch (`T<n>: <summary>`), no push
**Approach:** Short `README.md` plus one short guide per sub-command in `docs/skills/`, each with a simple flow and a collapsed detailed flow. Rejected: moving the full README text into docs (repeats `references/`, goes stale); trimming the README only (no room for flows).
**Assumptions:**
- `init` and `clean` get only a simple flow; their process is short.
- The verdict table moves to `evals/README.md`, so there is no `docs/benchmarks.md`.
- Exact byte counts are not repeated. `docs/architecture.md` uses rounded numbers and points to `scripts/check-skills.sh`.
- `skills/` does not change, so no skill version bump.
- Mermaid blocks are checked with a one-off `npx` run of mermaid-cli outside the repo. No dependency is added. If it cannot run, report it under `Not run`.
- The untracked files (`.DS_Store`, `evals/.DS_Store`, `evals/memory-pilot/`, two `grade.json` files) stay untouched and uncommitted.
**Out of scope:** Indonesian translation; changes to skill rules, `install.sh`, or CI; new benchmark runs; screenshots or GIFs.
**Security:** none: docs only. The install commands move or stay unchanged.
**Created:** 2026-12-14 15:14 (WIB)
**Updated:** 2026-12-14 15:14 (WIB)

## Writing rules (all tasks)

- English, short sentences, simple words. Explain a technical term at first use, or leave it out.
- Facts come from `skills/grimoire/` and the current README. Do not invent features or results.
- Full rules stay in `skills/grimoire/references/`; docs link to them and do not copy them.
- Use relative links only for files in this repo.

## Sub-command page (about 40-80 lines, diagrams not counted)

1. Title and one plain sentence: what it does for you.
2. When to use it, and when not to.
3. Try it: 1-2 example prompts, with the Claude Code/OpenCode and Codex call.
4. How it works: simple mermaid flow, 5-8 boxes, everyday words.
5. `<details><summary>Detailed flow</summary>`: full mermaid flow with a blank line before and after the code fence (not for `init` and `clean`).
6. What you get: files written and the report.
7. Limits: known gaps and benchmark status in one line, linked to `evals/README.md`.
8. Full rules: links to the matching `references/` files.

## Tasks

### [x] T1. Guides for `plan`, `code-rules`, `debug`, `task-log`

- Waits on: none
- CODER: native (accuracy against the rules needs judgment)
- Files: `docs/skills/plan.md`, `docs/skills/code-rules.md`, `docs/skills/debug.md`, `docs/skills/task-log.md` (new)
- Interface: the page structure above. `plan.md` keeps the current README plan flow as its detailed flow and includes a short grill mode section.
- Test: every box and branch in a flow matches a rule in the matching reference file.
- Edge cases: a special case left out of the simple flow: one line under the diagram says so.
- Verify: link check and mermaid check on the 4 files -> no broken link, every block renders

### [x] T2. Guides for `self-learn`, `ui-design`, `init`, `clean`

- Waits on: T1 (same page style)
- CODER: native
- Files: `docs/skills/self-learn.md`, `docs/skills/ui-design.md`, `docs/skills/init.md`, `docs/skills/clean.md` (new)
- Interface: the page structure above. `ui-design.md` shows build and review as two paths. `init.md` keeps the settings JSON example.
- Test: the settings example equals the defaults in `references/settings.md`.
- Edge cases: `clean` runs only on an explicit call and deletes only after confirmation: stated at the top of its page.
- Verify: link check and mermaid check on the 4 files -> no broken link, every block renders

### [x] T3. Move the remaining README detail

- Waits on: none
- CODER: native
- Files: `docs/installation.md`, `docs/architecture.md`, `docs/credits.md`, `CONTRIBUTING.md` (new); `evals/README.md` (edit)
- Interface:
  - `installation.md`: pinning a ref, no-git install, clone and symlink, manual copy, uninstall, compatibility matrix.
  - `architecture.md`: what a skill is, the two-tier router, which file loads when, rounded token cost.
  - `credits.md`: the full References & Sources text, with every link and license kept.
  - `CONTRIBUTING.md`: authoring rules (link to `AGENTS.md`), git hooks, CI, releases.
  - `evals/README.md`: current verdict table at the top of `Latest results`.
- Test: every section of the current README has a new home, or is listed in the report as dropped with a reason.
- Edge cases: a source or license line lost in the move: compare all URLs in the old section with `credits.md`.
- Verify: link check on the 5 files -> no broken link; URL compare for credits -> no missing URL

### [ ] T4. Rewrite `README.md` as a landing page

- Waits on: T1, T2, T3
- CODER: native
- Files: `README.md`, `AGENTS.md`, `CHANGELOG.md` (edit)
- Interface: README order, about 120 lines:
  1. One-sentence pitch in everyday words, badges, and "What is a skill?" in 2 sentences.
  2. The problems it solves (4 short lines).
  3. Before/after from the `learn` benchmark: the audit rule was given once, then a new session started. Audit note written in 0/3 runs without Grimoire, 3/3 with it. Say this is OpenCode, that Claude Sonnet gained less (its baseline also passed), and that Claude Haiku is not proven. Link to `evals/README.md`.
  4. Install: review the script, run it, link to `docs/installation.md`.
  5. Try it first: "grill me" about the reader's own idea, with the call for each tool.
  6. How it works: one mermaid flow (request -> Grimoire picks a sub-command -> agent works -> result is checked).
  7. Table of 8 sub-commands: one plain line each, linked to its guide.
  8. Does it work?: 2-3 honest sentences, what is proven and what is not, with a link.
  9. Links: architecture, contributing, credits, license.
- `AGENTS.md`: a new skill or sub-command also needs a page in `docs/skills/`. Update the pointers that now lead to `docs/` or `CONTRIBUTING.md`.
- `CHANGELOG.md`: an entry under `Unreleased`; the "README References & Sources" pointer there becomes `docs/credits.md`.
- Test: all 8 guides are linked from the README table; no "NOT PROVEN" result is presented as a gain.
- Edge cases: a tool that uses another call syntax: show `$grimoire` for Codex, and auto-trigger only for Antigravity.
- Verify: `wc -l README.md` -> at most 140; link and mermaid check on all docs -> pass; `make check` and `make test-hooks` -> pass; `git diff --stat development -- skills/` -> empty

## Review focus

- A flow or claim that does not match the skill rules: covered by T1, T2
- Text or credit lost in the move: covered by T3
- Benchmark result oversold: covered by T4
- Mermaid inside `<details>` on GitHub: the user checks it after the push
