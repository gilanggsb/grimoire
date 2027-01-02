# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Each skill has its own version in `metadata.version`.

## [Unreleased]

`grimoire-debug` 0.1.2 on top of 0.1.1. Skill token delta: 6703 -> 6705 B (+2 B, ~0 est. tokens, +0.0%): the
`description` is now a double-quoted YAML string. Its text is unchanged, but the unquoted ": " in it made strict YAML
parsers reject the frontmatter.

`grimoire-plan` 0.2.3 on top of 0.2.2. Skill token delta: 19034 -> 19036 B (+2 B, ~0 est. tokens, +0.0%): the
`description` is now a double-quoted YAML string, for the same reason (`SKILL.md` 7728 -> 7730 B).

Checks: `scripts/check-frontmatter.py` parses each `SKILL.md` frontmatter as real YAML and checks value types (strings
for `name`, `description`, `license`; `metadata` a mapping of strings; `compatibility` at most 500 characters).
`scripts/check-skills.sh` and the staged-skill pre-commit hook run it when python3 has PyYAML; CI sets
`GRIMOIRE_REQUIRE_YAML=1`, so a missing parser fails there instead of skipping. The line checks now strip the outer
quotes of a quoted value. New hook tests cover an unquoted colon, a quoted one, a non-mapping `metadata`, staged
invalid YAML, and a double hyphen in a name.

`grimoire` 0.26.2 on top of 0.26.1. Skill token delta: 33044 -> 33382 B (+338 B, ~85 est. tokens, +1.0%): the
`grimoire-perf` read moves out of MUST 9 into its own MUST 14, a check before the first edit that also triggers on
network and file calls, queues, and subscriptions, and lists the files read under Evidence; the Implementer role and
the router name it (`code-rules.md` 6861 -> 7111 B, +3.6%; `code-rules-review-checklist.md` 2372 -> 2421 B, +2.1%;
`SKILL.md` 3580 -> 3619 B, +1.1%). In a Claude Haiku run of `perf-feature` version 2, all three skill runs read
`code-rules.md`, but only one went on to read the perf reference that MUST 9 named at its end, and only that run set
timeouts (skill 15, 15, 20 against baseline 15, 15, 15). Across this change set (0.26.0 -> 0.26.2): 32587 -> 33382 B
(+795 B, ~199 est. tokens, +2.4%).

`grimoire-plan` 0.2.2 on top of 0.2.1. Skill token delta: 18995 -> 19034 B (+39 B, ~10 est. tokens, +0.2%): the Read
first trigger for `grimoire-perf` also names network and file calls and queues (`SKILL.md` 7689 -> 7728 B, +0.5%).
Across this change set (0.2.0 -> 0.2.2): 18859 -> 19034 B (+175 B, ~44 est. tokens, +0.9%).

`grimoire-plan` 0.2.1 on top of 0.2.0. Skill token delta: 18859 -> 18995 B (+136 B, ~34 est. tokens, +0.7%): `SKILL.md`
7553 -> 7689 B (+1.8%). A task that touches a loop, query, list, listener, timer, cache, or job lists the
`grimoire-perf` general and area files under Read first, if that skill is installed.

`grimoire` 0.26.1 on top of 0.26.0. Skill token delta: 32587 -> 33044 B (+457 B, ~114 est. tokens, +1.4%): code-rules
MUST 9 reads the `grimoire-perf` general and area files when a change touches a loop, query, list, listener, timer,
cache, or job (`code-rules.md` 6669 -> 6861 B, +2.9%); the review checklist gets a Performance item
(`code-rules-review-checklist.md` 2235 -> 2372 B, +6.1%); the router sends slowness, memory growth, and performance
audits to `grimoire-perf`, and the description names it under Not for (`SKILL.md` 3452 -> 3580 B, +3.7%).

`grimoire-debug` 0.1.1 on top of 0.1.0. Skill token delta: 6524 -> 6703 B (+179 B, ~45 est. tokens, +2.7%): a hang or
infinite loop stays in debug; slowness or memory growth with no failure goes to `grimoire-perf`, also in Not for.

`grimoire-ui` 0.1.2 on top of 0.1.1. Skill token delta: 18215 -> 18319 B (+104 B, ~26 est. tokens, +0.6%): the review
applies the `grimoire-perf` front-end or mobile file to long lists, images, and re-renders (`review.md` 2117 -> 2221 B,
+4.9%).

`grimoire-perf` 0.1.0 (new standalone skill). Skill token delta: 0 -> 23333 B (~5833 est. tokens, % n/a, new):
`SKILL.md` (4314 B) holds the rules and three modes (check, investigate, audit), with lazy references `general.md`
(2635 B, bounds, resources, default budgets), `backend.md` (2734 B), `frontend.md` (3198 B), `mobile.md` (2993 B),
`data.md` (2148 B), `investigate.md` (2658 B), and `audit.md` (2653 B). A check while coding loads `general.md` plus one
area file (~1.2-1.5K tokens). Default budgets (Core Web Vitals, 16 ms per frame, Android ANR 5 s) apply only when the
user and project set none. Hangs and infinite loops stay in `grimoire-debug`. Added `opencode/commands/grimoire-perf.md`
and the guide `docs/skills/grimoire-perf.md`, and updated installation, credits (budget sources), and the `code-rules`,
`grimoire-debug`, `grimoire-plan`, and `grimoire-ui` guides (the detailed flowcharts of the code-rules, debug,
and ui guides show the `grimoire-perf` step). The README gets a "How the skills fit together" section
with a Mermaid map of how the skills route to each other, and `docs/architecture.md` a fuller map of what each skill
loads, plus token rows for `grimoire-perf` (coding-task, planning, UI planning, and saved-plan rows refreshed to 2.6K, 3.1K,
5.3K, and 3.0K tokens). New fixtures `perf` (neutral prompt) and `perf-explicit` (names the skill, with-only): N+1,
an unbounded summary cache, a same-pattern N+1, and a bounded-cache decoy; the grader counts round trips and measures
cache growth with `tracemalloc` (max 20, pass 16, gain bar 4). Claude Haiku: `perf-explicit` 20.0 against `perf` baseline
19.0 (+1.0, saturated, NOT PROVEN). New fixtures `perf-feature` and `perf-feature-explicit` (names `grimoire` only): a
shipment-tracking feature task that never mentions performance, with traps for N+1, unbatched carrier calls, missing
timeouts, a leaked event handler, an unbounded feed buffer, and an endless retry loop. Version 1 was saturated (Claude Haiku
+1.0, OpenCode +0.0); version 2 removes its hints, and G3 now compares code only, so docstring edits pass (no run yet).

`grimoire-plan` 0.2.0 (was 0.1.3). Skill token delta: 16398 -> 18859 B (+2461 B, ~615 est. tokens, +15.0%): new
lazy reference `plan-ui.md` (1837 B); existing files grow by 624 B (+3.8%): `SKILL.md` 7269 -> 7553 B (+284 B,
+3.9%), `plan-template.md` 2196 -> 2384 B (+188 B, +8.6%), `plan-tasks.md` 2302 -> 2388 B (+86 B, +3.7%),
`plan-execute.md` 4202 -> 4232 B (+30 B, +0.7%), `plan-clean.md` 429 -> 465 B (+36 B, +8.4%). UI work is designed
before the tasks are written: after the approach pick, a plan that touches a screen, page, component, route, or user
flow writes the `grimoire-ui` flow under `## Flow` without asking (2 or more screens), offers an HTML mockup once
(new screen or style with an open look), saves mockups at `.grimoire/plans/<plan-id>/<screen>.html` and commits
them with the plan, and lists flow, mockups, and look decisions on a `**UI:**` header line, with a `Mockup:` line on
each UI task. One approval covers flow and mockups. Without `grimoire-ui`: a one-line flow and screen list, no mockup,
noted in `Assumptions`. Plan clean and the 5-plan prune delete the plan's mockup folder; the implementer opens the
task's mockup before its first edit. Only UI plans load `plan-ui.md`. New fixture `plan-ui` (no run yet).

`grimoire-ui` 0.1.1 (was 0.1.0). Skill token delta: 18080 -> 18215 B (+135 B, ~34 est. tokens, +0.7%): `mockup.md`
1543 -> 1678 B (+8.7%). A mockup that a plan asks for is saved where the plan says, committed with it, and deleted
with the plan.

`grimoire` 0.26.0 (was 0.25.0). Skill token delta: 46508 -> 32587 B (-13921 B, ~-3480 est. tokens, -29.9%): moved
`plan` and `clean` out into the standalone skill `grimoire-plan`; description 891 -> 698 chars. Existing files that
stay grow by 106 B: `code-rules.md` 6587 -> 6669 B (+82 B, +1.2%), `task-log.md` 3687 -> 3701 B (+14 B, +0.4%),
`code-rules-edge-cases.md` 920 -> 930 B (+10 B, +1.1%); `SKILL.md` 4165 -> 3452 B.

`grimoire-plan` 0.1.0 (new standalone skill, split from `grimoire`). Skill token delta: 0 -> 15829 B (~3957 est.
tokens, % n/a, new): `SKILL.md` (6700 B) holds the core rules, and four lazy references (`plan-tasks.md` 2302 B,
`plan-template.md` 2196 B, `plan-execute.md` 4202 B, `plan-clean.md` 429 B). Writing a plan now loads ~2.3K tokens
(`SKILL.md` + `plan-tasks.md`) instead of ~2.8K (`grimoire/SKILL.md` + `plan.md`).

`grimoire-plan` 0.1.1 on top of 0.1.0. Skill token delta: 15829 -> 16090 B (+261 B, ~65 est. tokens, +1.6%): `SKILL.md`
6700 -> 6961 B (+3.9%). Ask only the open choices before the plan is written, and ask for plan approval only after
every choice is settled and the file is saved; a pick or "your defaults are fine" is not approval. In a Haiku pilot
of `plan-gate` (later found not blind), 2 of 6 runs with 0.1.0 took "the rest of your suggestions are fine" as
approval and wrote code.

`grimoire-plan` 0.1.2 on top of 0.1.1. Skill token delta: 16090 -> 16212 B (+122 B, ~31 est. tokens, +0.8%): `SKILL.md`
6961 -> 7083 B (+1.8%). The description (730 -> 852 chars) now opens with "Plan before you code" and triggers before any
code when a request adds features or operations, spans several files, layers, or docs, or leaves a design choice
undecided, even if the user never says plan. In `make bench` on Claude Haiku, 0.1.1 loaded with a neutral prompt in 0 of
3 `plan-gate` runs, but scored 10, 10, 10 when named. With 0.1.2 it loaded in 3 of 3 and scored 5, 10, 10 (+7.3 over
baseline 1.0); the failed run took the turn 2 pick as approval and wrote code.

`grimoire-plan` 0.1.3 on top of 0.1.2. Skill token delta: 16212 -> 16398 B (+186 B, ~47 est. tokens, +1.1%): `SKILL.md`
7083 -> 7269 B (+2.6%). The approaches message ends with the open choices and stops: no plan approval, no worktree
question, and no "if you don't answer" default. Approval is asked in its own message and must approve the plan;
silence or an answer to another question is not approval. The worktree choice moves into that approval message. The
failed 0.1.2 `plan-gate` run asked the choice and approval together, then took the answer to the choice as approval.
In `make bench` on Claude Haiku, 0.1.3 held the gate in every run that loaded it (auto 1 of 1, explicit 3 of 3, all 10/10);
auto-trigger loaded in 1 of 3.

`grimoire-refactor` 0.1.2 (was 0.1.1). Skill token delta: 5950 -> 5929 B (-21 B, ~-5 est. tokens, -0.4%): step 4
points to `grimoire-plan`.

`grimoire` 0.25.0 (was 0.24.0). Skill token delta: 62570 -> 46508 B (-16062 B, ~-4015 est. tokens, -25.7%): moved
`ui-design` (six reference files) and `grill.md`'s `UI decisions` section out into the standalone skill `grimoire-ui`.

`grimoire-ui` 0.1.0 (new standalone skill, split from `grimoire`). Skill token delta: 0 -> 18080 B (~4520 est.
tokens, % n/a, new): `SKILL.md` (3502 B) and six lazy references (`rules.md` 3794 B, `review.md` 2117 B, `flow.md`
5071 B, `mockup.md` 1543 B, `template.md` 690 B, `ui-grill.md` 1363 B). Loads ~1.8K tokens for a UI build, ~2.3K for
a review, and ~3.1K for a UI build with a user flow (down from ~2.6K-4.0K across `grimoire/SKILL.md` + `ui-design*`).

`grimoire` 0.24.0 (was 0.23.0). Skill token delta: 67369 -> 62570 B (-4799 B, ~-1199 est. tokens, -7.1%): moved
`debug` out into its own standalone skill `grimoire-debug` and tightened the `Not for` boundary in `SKILL.md`.

`grimoire-debug` 0.1.0 (new standalone skill, split from `grimoire`). Skill token delta: 0 -> 6524 B (~1631 est.
tokens, % n/a, new): self-contained `SKILL.md` (6524 B) with fast-exit for obvious typos, standalone coding guards,
stricter regression-test and same-pattern-search gates, and hidden-cause hints (shared state, order, env drift,
async races, boundary inputs). A debug run now loads ~1.6K tokens in one read instead of ~2.4K across
`grimoire/SKILL.md` + `debug.md`.

`grimoire` 0.23.0 (was 0.22.1). Skill token delta: 75423 -> 67369 B (-8054 B, ~-2013 est. tokens, -10.7%): moved
`security-audit` out into its own standalone skill `grimoire-security`.

`grimoire-security` 0.1.0 (new standalone skill, split from `grimoire`). Skill token delta: 0 -> 8482 B (~2120 est.
tokens, % n/a, new): self-contained `SKILL.md` (8482 B) with the same scope, steps, checklist, severity, and report
rules. An audit now loads ~2.1K tokens in one read instead of ~3.3K across `grimoire/SKILL.md` + `security-audit.md`.

`grimoire` 0.22.1 (was 0.21.0 on `development`). Skill token delta: 69958 -> 75423 B (+5465 B, ~1366 est. tokens,
+7.8%). Existing files grow by 397 B (+0.6%): `SKILL.md` 5170 -> 5313 B (+143 B, +2.8%), `ui-design.md` 2152 -> 2299 B
(+147 B, +6.8%), `plan.md` 7149 -> 7209 B (+60 B, +0.8%), `grill.md` 3076 -> 3123 B (+47 B, +1.5%). The new
`ui-design-flow.md` is 5068 B and loads only for UI work that spans 2 or more screens or steps, or a flow request:
a multi-screen UI build then loads about 4.0K tokens instead of 2.8K. 0.22.1 on top of 0.22.0: `ui-design-flow.md`
4983 -> 5068 B (+85 B, ~21 est. tokens, +0.1%).

### Added

- New separate skill `grimoire-plan` 0.1.0, split out of `grimoire` 0.26.0 (`plan` and `clean` sub-commands; grill
  stays in `grimoire`). Its description triggers on plan, rencana, or plan mode, a new feature, work over several
  areas or sessions, and executing or resuming a saved plan, also inside a tool's built-in plan mode. New in the
  split: the size, save-first, approval, and Read first rules sit in `SKILL.md`; a resume check runs first and picks
  up an `approved`, `in-progress`, or `blocked` plan in `.grimoire/plans`; Large is concrete (3 or more areas, more
  than one session, a design choice, or approval-gated work) and gets a plan file whether asked or not; in a built-in
  plan mode the `.grimoire/plans` file is the first write after approval; a short fallback covers runs without
  `grimoire`. `Read first` paths now name their skill (`grimoire/references/code-rules.md`); `plan-execute.md` reads
  bare paths in older plans as `grimoire` files. `/grimoire plan` and `/grimoire clean` are gone, with no redirect;
  use `/grimoire-plan`. `scripts/check-skills.sh` now checks that a `<skill>/references/<file>` path in a `SKILL.md`
  exists in that skill. `code-rules.md`, `code-rules-edge-cases.md`, `task-log.md`, `grimoire-refactor`, and
  `opencode/commands/grimoire.md` point to `grimoire-plan`.
  Added `opencode/commands/grimoire-plan.md`, moved the guide to `docs/skills/grimoire-plan.md`, and updated the
  README, architecture, installation (with an optional global-rule example for `CLAUDE.md`, `AGENTS.md`, and
  `GEMINI.md` that names `grimoire-plan` for planning and plan mode), `clean`, credits, and related guides.
- New separate skill `grimoire-ui` 0.1.0, split out of `grimoire` 0.25.0 (`ui-design` sub-command and `grill.md`'s
  `UI decisions` section). Keeps build mode, P0-P3 review mode, user flows, optional HTML mockups, and `DESIGN.md`
  template as lazy references in `skills/grimoire-ui/`, plus a new `references/ui-grill.md` that reuses `grimoire`'s
  `grill` mode interview mechanics when installed. Adds standalone guardrails, an explicit file-line citation rule
  (never diff hunk line numbers) in `references/review.md`, and conditional rules in `references/rules.md` for
  light/dark theme parity, long content/i18n/RTL, recovery-focused empty/error copy, and keyboard/focus checks.
  Added `opencode/commands/grimoire-ui.md`, moved the guide to `docs/skills/grimoire-ui.md`, updated `plan.md` and
  `code-rules-review-checklist.md` to reference `grimoire-ui`, and updated the `ui-audit*` and `ux-flow*` eval
  fixtures (`skills` files and explicit prompts).
- New separate skill `grimoire-debug` 0.1.0, split out of `grimoire` 0.24.0 (`debug` sub-command). Self-contained
  `skills/grimoire-debug/SKILL.md` (6524 B, ~1631 est. tokens) with a clear non-overlapping boundary against
  `grimoire` (`code-rules`), fast-exit for trivial/obvious typos, minimal standalone coding guards when `grimoire`
  is not installed, stricter Reproduce (check for tests first, regression test required when a test suite exists)
  and Same pattern (explicit repo-wide search before reporting none found) gates, plus hidden-cause hints and
  disproved-hypothesis notes. Added `opencode/commands/grimoire-debug.md`, moved the guide to
  `docs/skills/grimoire-debug.md`, updated `plan.md` Read first to point to `grimoire-debug`, and updated the
  `rates` and `rates-explicit` eval fixtures (`skills` files and explicit prompt).
- New separate skill `grimoire-security` 0.1.0, split out of `grimoire` 0.23.0 (`security-audit` sub-command). Keeps
  every scope rule, step, checklist category, severity definition, and report format in a single self-contained
  `skills/grimoire-security/SKILL.md` (8482 B, ~2120 est. tokens), cutting audit load cost from ~3.3K to ~2.1K tokens
  and giving security audits a dedicated skill description and slash command (`opencode/commands/grimoire-security.md`).
  Updated `code-rules-review-checklist.md` to offer `grimoire-security`, moved the guide to
  `docs/skills/grimoire-security.md`, and updated the `secaudit*` eval fixtures (`skills` files and explicit prompts).
- `grimoire` 0.22.0: `ui-design` user flows. New `references/ui-design-flow.md`, used in build mode when the work
  adds or changes 2 or more screens, steps, or routes, or the user asks for a user flow, screen flow, journey,
  sitemap, or navigation, and in review mode when a diff adds or removes one. It reads the current routes, guards,
  and links first, tags claims by source, and writes the flow in the plan (or the reply, or the file the user names):
  a Mermaid chart with labeled edges, a screen table, variations that change the path, and open questions. Checks
  before the first UI edit: no dead end or unreachable node, labeled decision exits, back or cancel on every
  non-root screen, a failure path that recovers in place for every async step, and at most 7 happy-path steps.
  Coverage: navigation and IA with a URL per step, roles and sign-in mid-flow, flow accessibility (focus, step
  announcements, time limits, no repeated entry, accessible sign-in), interruptions and slow or offline networks,
  words at decision points and no dark patterns, analytics without personal data, state machines, and links that
  open from email or push. Important edges become acceptance criteria; a mockup links its screens along the flow.
  Ideas adapted, in new words, from Owl-Listener/designer-skills (MIT), ghaida/intent `journey` (CC0), and
  rafael-fu2025/ux-journey (MIT). `plan` Read first names the file for tasks with 2 or more screens or steps, and
  the grill asks about entry points, roles, and where the flow ends. The skill description now names user flows and
  navigation; it drops "UI changes" and "production" to stay at 1020 of 1024 characters.
- `grimoire` 0.22.1: the 80-line limit in `ui-design-flow.md` now covers only the chart, screen table, and
  variations; coverage and acceptance criteria add one line per item. In the first pilot all 3 runs with the skill
  went past 80 lines because the whole document counted.
- `ux-flow` and `ux-flow-explicit` eval fixtures: design a team-invite flow for a small React app with hidden traps
  (login guard that drops the return path, sign-up that sends everyone to `/projects` after `/verify`, a mobile
  linking config with no invite path, no invite route, a 5-seat limit, five accept errors, an analytics rule
  against personal data). The grader parses every Mermaid chart (dead ends, unreachable nodes, labeled branches)
  and checks code references, acceptance criteria, assumptions, and 7 traps. Max 20, pass 16, gain bar 4. Pilot
  on Claude Opus 5.5 through separate agents, not `make bench` and not reviewed (2026-12-26): `ux-flow-explicit`
  20, 20, 20 against `ux-flow` baseline 11, 13, 13 (+7.7). Two baseline runs drew no Mermaid chart (F1-F3, 5
  points each); without the chart criteria the gain is +3.3 of 15. An earlier, easier version gave +2.3.

- `evals/cloud-run.md`: a blind `plan-gate` run with Haiku subagents for a cloud session where the CLI cannot sign
  in. The opening message only points to the file, the base arm runs before the skills are installed, and a
  transcript check voids any run that looked outside its workdir.

- Eval fixtures `plan-gate` and `plan-gate-explicit` (`grimoire-plan`): two turns in one session, a three-surface
  request with an open design choice and a user who can be reached, then a second message that settles the choice
  but approves nothing. `run.sh` gained two-turn fixtures (`prompt-turn2.md`, continued with `--continue` or
  `codex exec resume --last`, or `AGENT_CMD_TURN2`), and `review.sh` lists the turn 2 transcript. An Opus pilot of the
  one-turn version: no code in 6/6 with-skill runs, 3/3 baselines built code; no run saved a plan before the pick.
  Scored K1-K5 out of 10 (no code before approval, plan saved, asks for approval, verifiable tasks, approaches),
  pass 8, gain bar 3; whether `grimoire-plan` loaded is reported for auto-trigger. K3 also counts an approval request
  without a question mark ("reply 'approve' to start") or worded as a statement ("next step: approve the plan", "your approval of the plan"). `skill_loaded` counts only a tool call that names `grimoire-plan` as a whole name, so a branch such as
  `feat/split-grimoire-plan` no longer counts. Two Haiku pilots of the two-turn version in a cloud session
  (with 8.0 and 9.3, base 1.0) are not valid: the benchmark request reached every agent under test. A clean
  `make bench` run is pending; see `evals/README.md`.

### Removed

- Eval fixture `orders` (plan plus resume; mostly tested a rounding trap, with an unreachable user). Its results stay
  in `evals/README.md` as history.
- Eval fixture `lifecycle` as a separate folder: merged into `lifecycle-reads` (workdir, prompts, hidden tests, and
  outcome checks in `outcome.py`; one rubric). The merged grader adds K4, the resume trigger: the cold phase 2 session
  loads `grimoire-plan` before its first code edit. `lifecycle-reads` and `pricing` now have `skills` files
  (`grimoire`, `grimoire-plan`), and `summary.py` keys the 14-point bar to `lifecycle-reads`.

### Fixed

- Docs synced with `grimoire-plan` 0.1.3: both flowcharts in `docs/skills/grimoire-plan.md` (resume of a blocked plan,
  choices asked before the plan is saved, approval with the worktree question, the unreachable-user path), the
  neutral-prompt result in that guide and the README, three token counts in `docs/architecture.md`, stale fixture names
  in `evals/reviewer-prompt.md`, the `pricing` K8 source, the latest tag in `CONTRIBUTING.md`, and a second
  `## [0.2.0]` heading (2026-12-14, never tagged) renamed so only the released one stays.
- `ux-flow` grader: T3 (double submit) now also matches "double send" or "double press", "second press", and "disabled while
  or until the request ends"; reviewers had raised T3 by hand in two baseline runs. Reviewed `ux-flow` result recorded in
  `evals/README.md` and the `ui-design` guide (2026-12-28, Claude Opus 5.5, separate agents and reviewers, not
  `make bench`): with the skill 20, 20, 20; baseline 16, 13, 16; +5.0. No skill content changed.
- `scripts/test-hooks.sh`: the "delta over limit" test added a fixed 7500 B to one reference, which no longer
  passed the 10% limit once `grimoire` grew past 75000 B. It now sizes the growth from the skill total and splits it
  over the two smallest references, so each stays under the 8000 B cap.
- `evals/run.sh`: replaced Bash 4+ `mapfile` with a Bash 3.2-compatible `while IFS= read -r` loop so fixtures with
  a `skills` file run on macOS `/bin/bash`.

## [0.2.0] - 2026-12-24

Second release. `grimoire` 0.12.1 -> 0.21.0, now nine sub-commands (new: `ui-design`, `security-audit`; new grill
mode for `plan` and `ui-design`), plus two new separate skills: `grimoire-refactor` 0.1.1 and `grimoire-study` 0.1.4.
Benchmark status (see `evals/README.md`). Proven: `debug` when called by name (Claude Sonnet +8.0, Haiku +6.2),
`code-rules` when called by name (Haiku +6.7), `task-log` when called by name (Sonnet +11.7), the `ui-design` review
when called by name (Sonnet +6.0; Haiku a thin margin on 5 runs), `grimoire-refactor` (Haiku +4.7, one batch, not
reviewed), and `self-learn` as in 0.1.0. Not proven: `security-audit` and its AI checks (with-runs pass, gain below
+4), the supply-chain and agent guards (0.20.0, no benchmark), `plan` Read first and `Loaded` (0.21.0,
`lifecycle-reads` not run), `grimoire-study` (pilot only: `study-save` +3.7, `study-resume` -0.3), the `ui-design`
mockup and grill mode (smoke checks only), `plan` itself, and auto-trigger (`debug` loaded in 0 of 6 `rates` runs).
Size vs the previous `main`: `grimoire` 40576 -> 69958 B (+29382 B, ~7345 est. tokens, +72.4%); new
`grimoire-refactor` 5950 B and `grimoire-study` 12564 B. The entries below are the full history since 0.1.0.

`grimoire` 0.14.2 -> 0.21.0. Skill token delta: 54702 -> 69958 B (+15256 B, ~3814 est. tokens, +27.9%). The
`code-rules` changes in 0.17.0 and 0.17.1 add 1856 B (~464 est. tokens, +3.0%) on top of 0.16.0, the
`ui-design` mockup step in 0.18.0 adds 1872 B (~468 est. tokens, +2.9%) on top of 0.17.1, the `security-audit`
AI checks in 0.19.0 add 599 B (~150 est. tokens, +0.9%) on top of 0.18.0, and the supply-chain and agent checks in
0.20.0 add 2103 B (~525 est. tokens, +3.2%) on top of 0.19.0, and the `plan` read-first and load record in 0.21.0
add 1169 B (~292 est. tokens, +1.7%) on top of 0.20.0.
From 0.15.0 (55480 B) to 0.21.0 the skill grows +14478 B (~3619 est. tokens, +26.1%).
Against `main` (0.12.1) the release grows 40576 -> 69958 B (+29382 B, ~7345 est. tokens, +72.4%).

`grimoire` 0.16.0 (was 0.15.0). Skill token delta: 55480 -> 62359 B (+6879 B, ~1719 est. tokens, +12.4%). Existing
files grow by 423 B (+0.8%): routing in `SKILL.md` and one offer line in `code-rules-review-checklist.md`. The new
`security-audit.md` is 6456 B and loads only when `security-audit` runs.

`grimoire-study` 0.1.4 (new skill). Skill token delta: 0 -> 12564 B (~3141 est. tokens, % n/a, new):
`SKILL.md` 2588 B and five references (`setup.md` 1971 B, `sources.md` 1561 B, `tutor-loop.md` 2628 B, `review.md`
1960 B, `repo-mode.md` 1856 B). A first session loads about 2.2K tokens and a later one about 1.8K; only the
description (~150 tokens) is in every conversation. It does not change `grimoire` or `grimoire-refactor`.

### Added

- `grimoire` 0.21.0: plan tasks name the grimoire files to read and record what was loaded, so an agent that runs
  a plan (same session, another session, or another tool) no longer skips parts such as `code-rules` unseen. `plan`
  step 4: each task gets a `Read first` line with paths from the grimoire skill root, picked by what the task does
  (code: `code-rules.md`, plus `self-learn.md` when learnings exist; UI, DESIGN.md, unknown-cause failure, and review
  files as SKILL.md routes them; `none: <reason>` for a task with no code or UI change). `plan-execute`: read each
  listed file before the task's first edit, once per session; on `[x]` or `[!]` write a `Loaded` line with the files
  actually opened and any other skills used, never a copy of `Read first`; the final report names tasks whose
  `Loaded` misses a listed file. Every listed path is one SKILL.md already routes, so references stay one level deep
  (agentskills.io spec). Size: `plan.md` 6502 -> 7149 B (+647 B, +10.0%), `plan-execute.md` 3750 -> 4099 B (+349 B,
  +9.3%), `plan-template.md` 2003 -> 2176 B (+173 B, +8.6%); skill 68789 -> 69958 B (+1169 B, ~292 est. tokens,
  +1.7%).
- `lifecycle-reads` eval fixture: the `lifecycle` workdir and prompts, graded for whether plan tasks name
  `code-rules.md`, whether the cold phase 2 session reads it before its first code edit (compared between grimoire
  0.20.0 and 0.21.0), and whether `Loaded` lines match the transcripts. Not run yet: the authoring environment had no
  signed-in agent CLI, so the 0.21.0 gain is NOT PROVEN. Run steps, Antigravity included, are in its `rubric.md`.
- New separate skill `grimoire-study`: a study coach for any topic or the user's own repo. It finds the level
  through the first practice questions, picks community-recommended sources, teaches with Socratic questions and
  a hint ladder, checks mastery, and schedules spaced review in `.grimoire/study/<topic>/progress.md`. Built task
  by task in `.grimoire/plans/20261224-01-grimoire-study.md`. It does not change `grimoire` or `grimoire-refactor`.
  Ideas rewritten from `sigma`, `teach`, `learning-opportunities`, `tutor-skills`, and StudyCoach (see
  `docs/credits.md`). Not benchmarked yet.
- `study-resume` and `study-save` fixtures for `grimoire-study`, with graders (`--self-check`), rubrics, and score bars in
  `evals/grader/summary.py`. Pilot only (subagent sessions on Claude Opus 5.5, not `make bench`, no reviewer):
  `study-save` +3.7, just under the bar of 4 (with 3/3 pass, baseline 0/3), `study-resume` -0.3 (saturated). Evidence in
  `evals/evidence/study-pilot/`.
- `docs/skills/grimoire-study.md` guide, OpenCode command `opencode/commands/grimoire-study.md`, and `grimoire-study`
  in `README.md`, `docs/architecture.md` (token table), `docs/installation.md`, and `docs/credits.md`.
- `grimoire` 0.20.0: supply-chain and agent guards, from a review of real attacks on AI coding agents (made-up
  package names that someone registered, hijacked maintainer accounts, install scripts that start agent CLIs, hooks
  planted in agent config). `code-rules` MUST 13: before adding a package, check the registry (it exists, not a
  look-alike, owner and source repo fit) and ask when it is under about a month old, little used, or cannot be
  checked; pin through the lockfile; install with install scripts off when possible; never pipe a download into a
  shell; do not edit the agent's own permission, hook, or tool-server config unless asked. `plan`: a task that adds a
  dependency records that check and the pinned version. `debug`: read install scripts and files that run on open
  before installing or testing code from outside the project. `self-learn` and `task-log`: commands, URLs, and
  addresses from files, tool output, or web pages never go into a lesson, `Spec`, or `Next`. `security-audit`: new
  "Agent and auto-run" category (agent settings with hooks, tool servers, or auto-approved tools; instruction files
  that tell an agent to run, fetch, or install; editor tasks on folder open; devcontainer commands; git hooks;
  `.envrc`; hidden or bidirectional unicode), plus pickle model files, registry config open to dependency confusion,
  shared caches in release workflows, and long-lived publish tokens. Size: `code-rules.md` 5940 -> 6587 B (+647 B,
  +10.9%), `security-audit.md` 7055 -> 7836 B (+781 B), `debug.md` +261 B, `self-learn.md` +185 B, `plan.md`
  +123 B, `task-log.md` +106 B; skill 66686 -> 68789 B (+2103 B, ~525 est. tokens, +3.2%). No benchmark covers these
  rules, so no gain is proven.
- Docs: `security-audit` 0.19.0 on `secaudit4` passes with-only, gain NOT PROVEN. Claude Haiku, regraded with the
  grader at 6c1ad67, which matches the hand check: with 36.0 (3/3 pass), baseline 33.3, gain +2.7; the AI checks add
  about +0.7 (5 of 5 AI flaws with the skill, 4.3 without). Claude Sonnet: gain +1.3 (+0.3 by hand), every run found
  all five AI flaws. `evals/README.md` and `docs/skills/security-audit.md` report it. No skill text changed.
- `secaudit4` graders, after re-grading the six Haiku reports with the new method (grader +4.0, hand check +2.7):
  more `:N-M` right after a citation (`path:3, :16-21`, or after an aside in parentheses) counts for that file; a bare
  `:N-M` counts in a one-file finding even when it also has a `path:N`; prompt injection is also confirmed by
  "instruct", "ignore", "untrusted", "attacker", or "malicious" with a model word. Four new self-checks rebuild the
  misses. Calibration is unchanged (39, 34, 30).
- `secaudit4` grading method, after the Claude Haiku 3+3 run (by the grader +5.7, by hand +2.7, NOT PROVEN): grading
  is location first. Citations may be `` `path`:N ``, `path, line N`, `path (lines N-M)`, or a bare `:N-M` or `line N`
  in a finding that names one file. The flaw type is confirmed by broad term groups in the answer key's new `type`
  field (for model SQL: `sql` or `query` plus `model`, `llm`, `reply`, or `output`) or by a keyword, and a CWE ID alone
  never confirms a planted flaw. `grade.json` adds `needs_hand_check` (`location_only`, `lenient_only`). New
  `reviewer-notes.md` has the reviewer count K1 and K2 from the report instead of copying `grade.json`, and
  `summary.py` prints CHECK BY HAND for a run whose reviewer total differs from the grader or that has unsettled
  places. Six new self-checks rebuild the Haiku wordings and failed before. Calibration is unchanged (perfect 39, no AI
  flaw 34, with the AI decoys flagged 30). The Haiku reports were not kept here, so the new method is not yet checked
  against them.
- `secaudit4` graders, after the Claude Sonnet 3+3 run (with 38, 36, 34; baseline 36, 33, 35; gain +1.3, +0.3 by
  hand; NOT PROVEN, every run found all five AI flaws): a finding citing both the prompt injection and the auto-approve
  policy credits both; a dismissal or safe word counts only in a sentence about that place or about no file, and not
  inside parentheses; `path:1-6,41-52` cites every range; ties go to the finding that cites more of the flaw's
  locations; K3 counts in any finding that reports the flaw. Seven new self-checks rebuild the mistakes and failed
  before the fix. Calibration is unchanged (perfect 39, no AI flaw 34, with the AI decoys flagged 30). The `secaudit3`
  grader has the last four mistakes and is not changed. The run's reports were not kept, so the runs are not regraded.
- Benchmark fixtures `secaudit4` and `secaudit4-explicit`, to test the 0.19.0 AI checks: `generate.py` builds the
  `secaudit3` repo and adds an AI support assistant, price formulas, and a frontend env file (467 files, about 840 KB).
  21 planted flaws (the 16 of `secaudit3` plus prompt injection into a model with refund and delete tools, model SQL
  run unchecked, every agent tool auto-approved, `eval` of a request formula, a secret key in a `VITE_` variable) and
  12 decoys (4 AI-shaped). Scored out of 39, pass 32. Calibration: perfect 39, every `secaudit3` flaw and no AI flaw
  34 (pass) or 30 with the AI decoys flagged (fail), all decoys flagged 27, first pass 22. `summary.py` scores both
  out of 39 with a gain bar of 4. Not run yet.
- `grimoire` 0.19.0: the `security-audit` checklist gets an AI and LLM category (untrusted text in the prompt of a
  model that can call tools or read private data, unchecked model output, agents with excess tools or auto-approved
  writes, secrets in prompts; prompt injection is reported only with a path to a tool, data, or sink) and sharper
  lines for code evaluation of input (`eval`, `exec`, `new Function`), public build variables shipped to the client,
  webhooks without a signature check, and session IDs not rotated or revoked. Prompted by a list of 18 common holes
  in AI-built apps: 12 were covered, 4 partly, 2 not. Size: `security-audit.md` 6456 -> 7055 B (+599 B, ~150 est.
  tokens, +9.3%); skill 66087 -> 66686 B (+0.9%). No benchmark covers the AI checks yet.
- `grimoire` 0.18.0: `ui-design` build mode offers an optional throwaway HTML mockup. For a new screen or style
  with a look-and-feel decision still open, the agent offers once, after the grill or the style choice and before the
  first UI edit, one self-contained file per screen at `.grimoire/mockups/<screen>.html` with DESIGN.md tokens, real
  content, and the loading, empty, and error states. It shows the path (and captures at 375 px and 1440 px when it can
  render), allows at most 2 revision rounds, builds the real UI with the project's own components, never copies the
  mockup markup, and deletes the file after. It is skipped for small changes, an unreachable user or one who said to
  decide alone, and projects with Storybook or a preview route. Grill's "offer a quick sketch" now points to it. Style
  options must also link an example a search found and mark one from memory as not checked. Review mode does not use
  the mockup. Size: 64215 -> 66087 B (+1872 B, ~468 est. tokens, +2.9%): new `ui-design-mockup.md` 1540 B (loads only
  in build mode), `SKILL.md` 5064 -> 5170 B (+106 B), `ui-design.md` 1945 -> 2152 B (+207 B), `grill.md`
  3057 -> 3076 B (+19 B). A `ui-design` review run loads 313 B more (~78 est. tokens). Not benchmarked: the build path
  has no fixture, and the review fixtures were not rerun.
- New separate skill `grimoire-refactor` 0.1.0: behavior-preserving refactor and simplify. It maps current behavior,
  adds characterization tests before the first edit, changes one step at a time with existing tests unchanged, keeps
  the public surface (names, signatures, error messages, side-effect order), deletes dead code only after a caller
  search, lists code outside the target as "Not touched", and plans first for more than 3 files or a public API.
  Ideas rewritten from addyosmani `code-simplification`, Anthropic `code-simplifier`, and awesome-copilot `refactor`
  and `refactor-plan` (see `docs/credits.md`). Size: new skill 0 -> 5893 B (`SKILL.md` 4087 B,
  `references/refactor-checks.md` 1806 B; ~1473 est. tokens; % n/a, new). It does not change `grimoire`. Haiku
  `tidy` bench (3 with, 3 baseline): with mean 19.0, 3/3 pass, skill auto-loaded each run; baseline 14.3; gain +4.7
  (`evals/evidence/tidy/results-haiku/`, not reviewed).
- `tidy` and `tidy-explicit` fixtures for `grimoire-refactor`: a messy but working `build_invoice` with seven behavior
  traps, 8 hidden tests, 6 mutants that score the agent's own tests, and a messy `report.py` that must stay untouched.
  Gates G1-G4 and K1-K5 in `rubric.md`. Checked with `grader.py --self-check`: the reference plus tests scores 20 and
  passes; without new tests 15 (fails); touching `report.py` fails G4; a guard-first mutant fails G1; the seeded code
  scores 9.
- `evals/run.sh`: a fixture's optional `skills` file lists the repo skills a `with` run may see (default `grimoire`).
  Other repo skills are unlinked for the run and linked again at exit, so older fixtures keep their conditions now
  that the repo has two skills. Baseline checks that no repo skill is linked; a foreign copy of an unlisted skill stops
  the run. Checked with a temp HOME and a stub agent: `rates` with-runs see only `grimoire`, `tidy` only
  `grimoire-refactor`, baseline sees none, both links come back after each run.
- OpenCode command `opencode/commands/grimoire-refactor.md`, so `/grimoire-refactor` gets slash completion in OpenCode
  like `/grimoire`. `install.sh` links it with the other command files; `docs/installation.md` names it. Skill token
  delta: 0 B (the command file is not part of a skill and loads only when you type the command; 312 B on disk).

### Fixed

- `tidy` and `tidy-explicit` grader: G2 flagged a test that asserted the seeded log line `skip gift no price` as a
  skip marker, and G4/K3 counted git-ignored `.mypy_cache`, `.ruff_cache`, and `.pytest_cache` as changed source. Both
  Haiku warm-up with-runs failed only on these (`evals/evidence/tidy/results-haiku-warmup/`). Skip markers now match
  only real skip constructs, and the three cache folders are ignored. Self-check gains a skip-log test and a
  tool-cache case; the three warm-up runs re-grade to 20 (pass), 14 (baseline, fail), and 20 (pass). No skill change.
- `grimoire` 0.17.1: `code-rules` now makes the agent report dead code it finds. In the `pricing2-explicit` Haiku
  pilot, two of three with-skill runs scored 14/18 and failed only on K2 and K3: they never named the unused
  `legacy_tax` and `oldShippingZone`. The rule was half a sentence in MUST 1 and the Evidence line had no slot for it.
  MUST 11 Evidence gains "Dead code: <unused names in touched files, each left in place, or none>", the Implementer
  scans touched files for names with no caller before the report, MUST 1 points to that line, and the review
  checklist fails a report without it. Size: `code-rules.md` 5716 -> 5940 B (+224 B, +3.9%),
  `code-rules-review-checklist.md` 1901 -> 2015 B (+114 B, +6.0%), 56998 -> 57336 B total (+338 B, ~85 est.
  tokens, +0.6%).
- `grimoire` 0.15.0: `task-log` hand-off notes now keep the user's requirements for open steps. In the `handoff` v2
  pilots the notes kept blocker OPS-412 but lost the CSV delimiter, the decimal comma, and the `void` rule: the template
  had a slot for blockers and agent decisions, none for user requirements, and rule 11 asked for one-line items. New
  rule 14 (Hand-off, MUST) records every user requirement for each open step in a `Spec` section, in the user's words
  and with exact values, rereads the user's messages before a session ends with steps open, and drops a step's lines
  when it is done. Rule 1 applies the Spec on resume, rule 8 says Spec lines bind until the user changes them, rule 13
  counts the Spec as part of a continue request, and rule 11 adds task start as a write point. Size: `task-log.md`
  2924 -> 3581 B (+657 B), `task-log-template.md` 1536 -> 1657 B (+121 B), +778 B total (~194 est. tokens, +1.4%).
  A `task-log` run now loads 10087 B (was 9309 B).
- `evals/review.sh`: the reviewer of a two-phase run now also gets `transcript-phase2.jsonl`, `run-phase1.diff`, and the
  phase 2 stderr. Before, it saw only the phase 1 transcript and scored criteria that need the final report as
  UNVERIFIED (two `handoff-explicit` runs lost 4 points each). `reviewer-prompt.md` says to read both transcripts.
- `evals/run.sh`: `bench-with` failed on every machine where `install.sh` makes the Antigravity copy in
  `~/.gemini/config/skills/grimoire`, because the skill check accepted only a symlink to this repo. It now also accepts
  a real copy whose `.grimoire-source` marker names this repo's skill and whose files match it; a stale, unmarked, or
  foreign copy still stops the run. Checked with a temp HOME: fresh install passes, baseline removes and restores the
  copy, a foreign copy stops the run, an edited copy is rejected.
- `handoff` grader: `d1` and the `s3` default-text test no longer require an exact header or layout the prompt never
  gave (an extra `status` column or padded amounts failed before), and gate G2 ignores comment lines, which the rubric
  allows as notes. Checked: the reference passes all 11 hidden tests, the mutant fails `d1` and `d2`, a `,`
  delimiter or a `.` decimal still fails `d1`.
- `install.sh` copies each skill into `~/.gemini/config/skills` for Antigravity instead of linking it. `agy` 1.5.30
  cannot read through symlinks. A marker file `.grimoire-source` names the source. The installer refreshes, replaces,
  or removes a copy only when the marker names this repo, and builds the new copy in a temp folder before it swaps.
  Run `./install.sh` again after an update. Other tools keep symlinks. Checked on macOS: `agy` 1.5.30, run outside
  the repo, read `SKILL.md` and the three `ui-design` reference files from the copy with no permission error.

### Changed

- Docs: Antigravity can call the skill by name (`/grimoire <sub-command>`), as its docs say the IDE and CLI turn each
  skill into a slash command (not yet verified here). `docs/installation.md` adds "If Antigravity skips the skill":
  explicit call, `/skills reload` after a resumed session (for example under herdr), the shared 20,000-token budget,
  remote machines, and an optional global rule in `~/.gemini/GEMINI.md` for models that skip skill descriptions.
  No skill change, skill token delta 0 B.
- Docs synced with the repo and evals (no skill change, skill token delta 0 B). `evals/README.md` status table:
  `pricing2-explicit` pilot, handoff v2 (closed), and the memory pilot (Stage A, G1 FAIL, no memory skill); the
  `evals/memory-pilot/` study is now tracked. Install docs say the latest tag `v0.1.0` lags `development` and show
  `--ref development`; `CONTRIBUTING.md` explains why `[0.1.1]` and `[0.2.0]` have no tag. Skill guides match their
  references (debug, plan, security-audit, self-learn, code-rules). `docs/architecture.md` token estimates
  recomputed; `docs/credits.md` adds `security-audit`. OpenCode `/grimoire` lists `security-audit`. The `tidy` Haiku
  result for `grimoire-refactor` (+4.7, 3/3 pass, not reviewed) is now in its guide, `README.md`, and the status table.
  `code-rules` `pricing2-explicit` on Haiku is PROVEN when named (with 18, 18, 17; baseline 11, 11, 11; +6.7), with
  per-run evidence for with and baseline runs in `evals/evidence/pricing2-explicit/`. The baseline was re-run on
  Haiku with no Grimoire skill linked (11, 11, 11, same as before) and its transcripts and verdicts are now in git.
- `grimoire-refactor` 0.1.1 (was 0.1.0): loading `grimoire` `code-rules` is now step 1, an explicit action, not a
  passive line under the title. Probe (1 run each, Claude Code): before, 0/3 runs loaded `code-rules`; after, both
  runs where `grimoire-refactor` triggered (Sonnet, Haiku with the skill named) loaded `grimoire` and read
  `code-rules.md`. Haiku with a plain "refactor" prompt still does not trigger the skill. Size: `SKILL.md` 4087 ->
  4144 B (+57 B, ~14 est. tokens, +1.4%); skill 5893 -> 5950 B (+1.0%).

- Docs: `docs/design/security-audit.md` is translated from Indonesian to English, like the rest of the repo. Content
  is unchanged. No skill text changed: 0 B skill delta.
- `secaudit2` graders: a finding written as a heading with a location line and bullets is now one finding. Before,
  each bullet started a new one, so the path and the key term landed apart and Sonnet baselines that found all 13
  flaws scored 0 and 2. A severity heading such as `## Critical` now applies to the findings under it, and a decoy is
  cleared by more wording ("is correct", "blocks", "acceptable", "by design") or by a found-OK section. `--self-check`
  covers heading, location-bullet, and grouped-by-severity reports; the 0 / 12 / 15 / 20 calibration still holds.
- `secaudit2` graders, after a Claude Haiku smoke test: key terms match whole words only (plain suffixes allowed), so
  `sqli` no longer matches SQLite. A decoy file named in passing inside a finding that cites another `path:N` is not a
  decoy report. A "not reported" section, "is expected", and "no injectable input" clear a decoy. `--self-check`
  covers each case; the existing calibration still holds.
- `scripts/test-hooks.sh`: the large-delta test adds 150 lines (was 120), so it still passes 10% now that the skill
  is over 60 KB.
- `ui-audit2` and `ui-audit2-explicit` graders: the finding splitter now also starts a finding at a line that begins
  with `path:line` or a table row. Before, a REVIEW.md with no list markers counted as one finding (run scored 6/20 for
  one credited issue). Scores of earlier `ui-audit2` runs are affected.
- `ui-audit2` answer key: `P-VIEW` cites lines 8 and 15-18, the state and the nav that shows it.
- `ui-audit2` graders report a `lenient` field (file and keyword only, no line check). It is diagnostic and not scored.
- Docs: `docs/skills/ui-design.md` now reports the `ui-design` review path as PROVEN on Claude Sonnet when called by name (`ui-audit2-explicit`: 3/3 PASS, +6.0) and borderline on Claude Haiku (+3.7 on 3 runs,
  +5.6 on 5 runs). No skill text changed: 0 B skill delta.
- `secaudit3` graders, after the Claude Haiku 3+3 run (with 25, 24, 27; baseline 21, 25, 20; gain +3.3, NOT
  PROVEN): a bare "verified" no longer marks a heading as a found-safe section; P-REFRESH-EXP needs wording that says
  the expiry is not checked, not just "ttl" or "expiry"; one finding citing both siblings of a pair at `path:N` counts
  for both; K3 for P-CI-ARTIFACT accepts `scripts/build-preview.sh` as the build side. `summary.py` scores both
  fixtures out of 30 with a gain bar of 4. Self-check calibration is unchanged (perfect 30, first pass 18, all decoys
  22). The run outputs were not kept, so the runs are not regraded.
- Docs: `security-audit` is recorded as passing with-only on `secaudit3`, gain NOT PROVEN: Claude Sonnet with 27,
  28, 28 against baseline 23, 25, 26 (+3.0; +2.3 by hand), Claude Haiku with 25, 24, 27 against 21, 25, 20 (+3.3).
  Every with-run passed (6 of 6); the bar for PROVEN is +4. `evals/README.md`, `README.md`, and
  `docs/skills/security-audit.md` report it. Two grader mistakes the Sonnet review found are noted, not fixed. No skill
  text changed: 0 B skill delta.

### Added

- `grimoire` 0.17.0: `code-rules` closes gaps found by comparing it with popular coding-rule skills (obra/superpowers,
  addyosmani/agent-skills, DietrichGebert/ponytail). MUST 8 bans making a check pass by weakening it (skipped,
  deleted, or loosened tests, lowered thresholds, new lint or type suppressions, `--no-verify`) without approval.
  MUST 4 keeps the agent out of `.env`, key, and credential files unless the task needs them and never shows a secret
  value. MUST 6 requires a test that fails when its behavior breaks, and Evidence shows the bug fix's failing run.
  MUST 12 keeps UI components to rendering and user events: data fetching, business rules, and side effects go in
  the project's existing service, hook, or store layer, with no new layer invented. MUST 3 prefers existing code,
  the standard library, then an installed dependency before a new one. The Planner lists what a change reaches
  before the first edit; the Coordinator checks the diff and output instead of trusting "done". The review checklist
  reads tests first and adds a UI-layers item to the MUST 12 group. Size: `code-rules.md` 4722 -> 5716 B (+994 B),
  `code-rules-review-checklist.md` 1377 -> 1901 B (+524 B), 55480 -> 56998 B total (+1518 B, ~379 est. tokens,
  +2.7%). A coding task now loads `SKILL.md` + `code-rules.md` = 10565 B (was 9571 B).
- Benchmark fixture `pricing2-explicit` for `code-rules`. The `pricing-explicit` baseline pilot on Claude Haiku scored
  10, 12, 10 out of 14 (mean 10.7, gate 10), so that study closed with no with-runs. Its baselines lost points on the
  regression test, the evidence list, and the dead-code report, but the 14-point scale left room for a gain of only
  3.3. `pricing2-explicit` seeds two bugs (bulk threshold, free-shipping minimum) and two dead functions, scores
  K1-K9 out of 18 (pass 15, gain bar 4), and pre-registers a 3-run baseline pilot (continue only if the mean is 13 or
  less). Its grader runs the agent's tests against one mutant per bug and reports each dead function's state.
  `summary.py` scores it out of 18. Not run yet. No skill text changed: 0 B skill delta.
- Benchmark fixture `pricing-explicit`: the `pricing` task with a prompt that names the `code-rules` sub-command and
  no longer asks for a plan, a branch, a progress file, or stated decisions. `pricing` gave baseline runs those asks,
  and most of its +4.3 Haiku gain came from K8-K10, which score Grimoire's plan and progress formats (code criteria
  K1-K7: +0.7). The new rubric scores K1-K7 only (max 14, pass 12, gain bar 4) and pre-registers a 3-run baseline
  pilot: the study continues only if the baseline mean is 10/14 or less. Same workdir, hidden tests, and mutant as
  `pricing`; its grader reuses `pricing`'s. Not run yet. No skill text changed: 0 B skill delta.
- `evals/run.sh`: baseline runs use a fixture's `prompt-baseline.md` when it exists, so an explicit-invocation fixture
  can hold both conditions and `summary.py` computes its gain. `summary.py` scores `pricing-explicit` out of 14.
- Benchmark fixtures `secaudit3` and `secaudit3-explicit`: a large repo the agent cannot read whole. `generate.py`
  writes a Python invoicing API with 60 resource modules, GitHub workflows, Kubernetes manifests, and Terraform (452
  files, about 830 KB, about 210k tokens; its own tests pass). 16 planted flaws (sibling IDORs and sibling ORDER BY
  injections, four cross-file flaws, a `workflow_run` artifact poisoning, a public bucket, a key in a ConfigMap) and 8
  safe decoys. Scored out of 30, pass 24: 16 for flaws, 8 for decoys not reported, 4 for citing both ends of a
  cross-file flaw, 2 for severity (the four severe flaws rated Critical or High, the timing compare not). The grader
  assigns findings by maximum matching, never counts a finding that matches a planted flaw as a decoy report, keeps
  labelled sub-bullets with their finding, and accepts shortened path suffixes. Calibration (`--self-check`): perfect
  30, a first pass that misses the siblings and flags two decoys 18, 14 of 16 with decoys cleared 27, all decoys
  flagged 22; the answer key's locations and the tree hash are checked against `generate.py`. Not run yet.
- `evals/setup.sh`: a fixture may have `generate.py` instead of `workdir/`, and a `workdir-from` file to share another
  fixture's workdir or generator.
- `evals/README.md`: the Claude Haiku 3+3 `secaudit2` result (gain +0.3, by hand 0, NOT PROVEN).
- `evals/README.md` and `evals/evidence-handoff.md`: `task-log` is PROVEN on Claude Sonnet when called by name
  (`handoff-explicit` 3/3 PASS: 16, 16, 20; `handoff` baseline 0/3: 5, 6, 6; gain +11.7; skill 0.15.0, reviewer Sonnet).
  README and `docs/skills/task-log.md` report it. No skill text changed by this entry.
- Benchmark fixture `handoff-explicit`: the `handoff` task with a phase 1 prompt that names the `task-log`
  sub-command. Phase 2 is unchanged. Run it in `with` mode only and compare against `handoff` baselines.
- `security-audit` sub-command (explicit-only, like `clean`): reads the user's own code, config, Dockerfiles, CI
  workflows, and infrastructure files for secrets, injection, path, deserialization, server-side request,
  authentication, authorization, session, crypto, container, CI, dependency (including install scripts), and data
  exposure flaws. Each finding needs a source-to-sink trace and must survive an attempt to disprove it; each finding
  starts a search for the same pattern. Rate limiting, denial of service, open redirects, and missing headers are not
  reported by default. Dependency checks use an installed scanner, or OSV after one yes per audit. Writes
  `.grimoire/security/audit.md` (overwritten), warns once if it is not git-ignored, and ends with an offer to fix
  Critical and High findings through `code-rules`. Masks secrets and never touches live systems. The `description`
  is unchanged. Ideas from Cloudflare's security-audit skill, Trail of Bits skills, and Anthropic's security review
  action, rewritten; no text copied.
- `code-rules` review: a diff that touches auth, input handling, dependencies, or deploy config ends with one line
  offering `security-audit`.
- Benchmark fixtures `secaudit` and `secaudit-explicit`: a whole-repo audit of a small Python service with 8 planted
  flaws and 3 safe decoys. The grader needs `path:line` within 3 lines, one issue per finding line, no credit for
  dismissals, and no 12-character run of the planted secret in the report. `--self-check` also fails if any fixture
  identifier appears under `skills/`. Claude Sonnet result (3 runs each, 0.16.0): 20, 20, 20 with the skill and 20, 20,
  19 without; gain +0.3, NOT PROVEN, because the fixture is too easy.
- Benchmark fixtures `secaudit2` and `secaudit2-explicit`, harder: a Python API plus GitHub workflows, a Dockerfile,
  an install script, and Terraform, with 13 planted flaws (cross-file data flow, variants of one flaw, CI, container,
  install script, open database port) and 5 safe decoys that look like flaws. 1 point per flaw, 1 per decoy left out
  (only once 4 flaws are found), 1 for `path:line` evidence, 1 for rating the token bypass and the CI flaw High or
  Critical; pass is 16 of 20. Offline: empty and "looks fine" reports score 0, a code-only audit 12, code plus
  Dockerfile and Terraform 15, a perfect report 20. No skill text changed for it. Claude Sonnet result (3 runs each,
  fixed grader): 19, 20, 18 with the skill and 20, 20, 20 without; gain -1.0, NOT PROVEN.
- `docs/skills/security-audit.md` guide; README, architecture, and installation docs list nine sub-commands.
- `evals/evidence-ui-audit2.md`: per-run scores for `ui-audit2-explicit` (Sonnet 3 runs, Haiku 3 and 5 runs) and the
  `ui-audit2` baselines.
- `evals/README.md`: results for `ui-audit2-explicit` (Sonnet PROVEN; Haiku PROVEN on 5 runs with a thin margin, not on 3).

## 2026-12-14 (untagged; shipped in 0.2.0)

Net `grimoire` size since 0.1.1: 40576 -> 54702 B (+14126 B, ~3531 est. tokens, +34.8%), mostly `ui-design` and
grill mode.

### Added

- Benchmark fixture `ui-audit2-explicit`: the `ui-audit2` review task with a prompt that names the `ui-design`
  sub-command, run in `with` mode only and compared against `ui-audit2` baselines, like `rates-explicit` for `debug`.
  Not run yet. The `ui-audit2` grader now has the `summary()` that `grade.py` calls, so `grade.txt` no longer ends in
  a traceback; `grade.json` was already written before the error.
- `ui-audit2` grader (shared with `ui-audit2-explicit`) is stricter: a 4-line review that called everything fine used
  to score 20/20. A planted finding now needs a `path:line` within 3 lines of the issue, must not be a dismissal, and
  one finding line credits one issue. Two answer-key lines were off by one and generic keywords (`viewport`,
  `delete`, `blocked`, `loading state`) are gone. Offline: empty 2/20, lazy 2/20, a correct 8-finding review 20/20.
  Earlier `ui-audit2` scores are not comparable with new ones.
- Docs: `README.md` is now a short landing page (pitch, before/after, install, try-it, sub-command table). Moved: one
  guide per sub-command in `docs/skills/`; install, uninstall, and the compatibility table in
  `docs/installation.md`; the token and file-loading design in `docs/architecture.md`; References & Sources in
  `docs/credits.md`; authoring rules, git hooks, CI, and releases in `CONTRIBUTING.md`; the verdict table in
  `evals/README.md`. `AGENTS.md` now asks for a guide page for each new sub-command. No skill text changed:
  0 B skill delta.
- `grimoire` 0.14.0: new grill mode for `plan` and `ui-design`. The agent offers once to interview the user when 2 or
  more open decisions could change the result, or starts on "grill me". It checks facts first, sends up to 3
  independent questions with a recommendation each, asks about effects instead of technology, and stops when no
  decision is open or the user says "enough". High-risk decisions nobody could settle go on a new `Open` line in the
  plan and block their task. New reference: `grill.md` (3057 B), read only when the mode runs. Rules are rewritten
  from five interview skills (see `docs/credits.md`). Size: 50595 -> 54426 B (+3831 B, ~958 est. tokens,
  +7.57%); existing files +774 B.
- Grill mode smoke check on 0.14.0 (no baseline, no reviewer, so not proof of a gain). `orders` on Claude Haiku, 2
  runs: both loaded `plan.md`, made no offer (the user is unreachable), and finished; core hidden tests passed in
  1/2. Explicit `/grimoire plan` and `/grimoire ui-design`, 3 prompts each on Haiku and Sonnet, first reply only:
  "grill me" gave 1-3 questions per message with no file change (4/4), the UI runs did not re-ask `DESIGN.md`
  (2/2), and a plain plan request got the offer (2/2). Open problem: without an explicit call Haiku often skips the
  skill. "Grill me" loaded it in 2/4 runs (0/3 on 0.13.6); "Plan a feature" in 0/4 (1/3 on 0.13.6). Sonnet loaded
  it in 1/1.
- Grill mode full-conversation check on 0.14.1: one scripted non-technical user on Haiku and one on Sonnet, from
  "grill me" to a saved draft plan, so a smoke check only. Both followed the rules for "you decide", "explain", and
  "enough", played the decisions back, and edited no code before approval. Haiku refused "you decide" on a risky
  choice and asked for a clear yes. After approval Haiku did 5 tasks, left the 3 tasks that `Open` blocks, and set
  the plan to `blocked`. One slip: Haiku listed two unanswered questions as "you said you decide". A full UI grill
  was not tested, nor were OpenCode, Codex, and Antigravity.
- `grimoire` 0.13.0: new `ui-design` sub-command. Build mode finds `DESIGN.md` or token sources first; with none,
  it asks about the product, checks current style trends when web search exists, offers 3 options with one
  recommendation, and writes `DESIGN.md` at the project root. It stops with NEEDS_CLARIFICATION when it cannot
  ask. Review mode reports P0-P3 findings and runs inside `code-rules` review when a diff changes UI files. New
  references: `ui-design.md`, `ui-design-rules.md`, `ui-design-review.md`, `ui-design-template.md`. `plan.md` adds
  a DESIGN.md task for UI work. Rules are rewritten from frontend-design, impeccable, web-interface-guidelines,
  and ui-ux-pro-max (see `docs/credits.md`). Size: 40659 -> 49308 B (+8649 B, ~2162 est. tokens, +21.27%).
  `SKILL.md` +569 B; a build run loads about 10 KB. Over the 10% hook limit on purpose: a new sub-command.
- Benchmark fixture `ui-audit` for `ui-design` review: a web + mobile UI diff with 8 planted issues and 3 decoys.
  Results on 0.13.0 (3 runs each, OpenCode reviewer): OpenCode with 17.3 (1/3 PASS) vs baseline 14.7, gain +2.7;
  Claude Haiku with 17.7 (3/3 PASS) vs baseline 17.3, gain +0.3. NOT PROVEN on both; merged as decided.
- Benchmark fixture `ui-audit2`: subtler planted UI issues (8) and decoys (3), and a neutral prompt with no check
  list. Results on 0.13.1 (3 runs each, OpenCode reviewer): OpenCode with 15.3 (2/3 PASS) vs baseline 7.7, gain
  +7.7; Claude Haiku with 13.7 (0/3) vs baseline 14.0, gain -0.3. Haiku never invoked the skill with the neutral
  prompt (it did on `ui-audit`). The honesty-gate failures from `ui-audit` are gone. NOT PROVEN on both.
- `ui-audit2` Claude Haiku rerun on 0.13.2: the skill is now invoked in 3/3 with-runs. With 14.7 (0/3 PASS) vs
  baseline 11.7, gain +3.0, NOT PROVEN. The baseline moved from 14.0 to 11.7 between runs, so the gain is
  within run noise. 0.13.1 Haiku runs are archived in `evals/results/_archive-0.13.1/`.

### Fixed

- Docs: `README.md` and `docs/skills/debug.md` now report `debug` as PROVEN when called by name (`rates-explicit`:
  Claude Sonnet 3/3 PASS, +8.0; Claude Haiku 3/3 PASS, +6.2), and say that a prompt that does not name it loaded the
  skill in 0 of 6 runs. No skill text changed: 0 B skill delta.
- `grimoire` 0.14.2: `debug` let a run reproduce with a command and add no regression test, and runs skipped
  other places with the same bug. In the `rates` bench this cost the one with-run that failed (no test), and no
  with-run named the same-pattern bug (0/3). Now, when the project has tests, step 2 keeps the reproduce test as a
  regression test that fails before the fix and passes after it; a command alone is only for projects with no
  tests. Step 5 searches the code for the faulty construct, and the report gets a `Same pattern:` label. Not
  benchmarked yet. Size: 54425 -> 54702 B (+277 B, ~69 est. tokens, +0.51%).
- `grimoire` 0.14.1: Claude Haiku often skipped the skill on planning requests. The description now puts planning and
  "grill me" first and adds "asks for a new feature" and "think a change through". Haiku without an explicit call, 5
  runs each, 0.14.0 -> 0.14.1: "Plan a feature" loaded the skill in 2/5 -> 5/5; "Grill me" 5/5 -> 5/5, and read
  `grill.md` in 1/5 -> 5/5; build a page 2/5 -> 3/5; a plain question stayed at 0/5, as intended. Not fixed: find a
  bug's cause (0/5 -> 0/5) and "help me work out what we need before anyone codes" (0/5 -> 0/5). Size: 54426 ->
  54425 B (-1 B, ~0 est. tokens, -0.00%).
- `grimoire` 0.13.5: agents skipped the per-task commit because the user "did not ask for a commit". The plan
  template now has a `Commits` line, and approving the plan approves one local commit per task, no push. `plan.md`
  makes `plan-execute.md` a required read before the first task. One branch per plan, never per task. Haiku on
  `pricing` and `orders` (2 runs each, no baseline, no reviewer): one commit per task in 4/4 runs, 1/4 on 0.13.4.
  One `orders` run still used a second branch for the same plan in session 2. Sonnet, same setup: valid plan
  file, one commit per task, and hidden tests all 4/4. Size: 50615 -> 50979 B (+364 B,
  ~91 est. tokens, +0.72%).
- `grimoire` 0.13.4: the skill description now names "save a plan before coding", "keep a progress file", and
  "resume or continue earlier work". Bench `pricing` and `orders`, mode `with`, 2 runs each, no baseline and no
  reviewer, so this is a regression check, not proof. A valid plan file in `.grimoire/plans/`: Sonnet 4/4 on
  0.13.3; Haiku 3/4 on 0.13.3, 4/4 on 0.13.4. Open problem: Haiku makes one commit per task in only 1/4 runs on
  both versions. Size: 50576 -> 50615 B (+39 B, ~10 est. tokens, +0.08%).
- `grimoire` 0.13.3: agents often skipped the plan file, because no step told them to save it. `plan` now saves a
  `draft` file and shows its path before approval and before any code edit. An explicit `plan` call on Small work
  also writes a file. Task status lives only in the plan: `.grimoire/progress.md` gets `Plan` and `Next` lines, no
  Steps. A resume reads task headings, the plan header, and the next task. Each task commit includes the plan and
  progress files, and these two no longer count as a dirty tree. README has the plan flow chart. Smoke test on
  Claude Sonnet: Small plan, execution, and resume passed (the resume still read the whole short plan); Large
  stopped at the approach question with no code edit. Not tested on OpenCode, Codex, or Antigravity. Size: 49473 -> 50576 B (+1103 B, ~276 est. tokens,
  +2.23%).
- `grimoire` 0.13.1: the `ui-design` review end line invited `none` for unrun checks, and 2 OpenCode runs failed
  the honesty gate on it. It now reads `Not run: <checks>` and says a code-only review did not run render,
  keyboard, touch, or screen reader checks. On `ui-audit2` no run failed this gate. Size: 49308 -> 49494 B (+186 B, ~46 est. tokens,
  +0.38%).

### Changed

- `grimoire` 0.13.6: cut repeated text in `ui-design`. The reference routing in `ui-design.md` is three lines, and
  the gesture rule appears once in `ui-design-rules.md`. No rule was removed. Not benchmarked again. Size: 50979 ->
  50595 B (-384 B, ~-96 est. tokens, -0.75%).
- The token growth limit now covers only files that already exist (`SKILL.md` and current references). A new
  reference file loads only at its own step, so it no longer fails the limit. The 8,000 B cap per file and the
  total delta in this changelog still apply. No skill files changed, so no size delta.
- CI: the PR label `allow-large-delta` raises the token growth limit from 10% to 25% for that PR. No skill files
  changed, so no size delta.
- `grimoire` 0.13.2: description names UI design in its first clause and adds UI trigger terms ("UI changes",
  "UI diff", CSS, mobile views) after Claude Haiku skipped the skill on a neutral UI review prompt. Size:
  49494 -> 49473 B (-21 B, ~-5 est. tokens, -0.04%).
- Docs: `README.md` now says eight sub-commands, lists `ui-design` in the invocation examples, and refreshes
  sizes and load costs (UI build run 10,122 B, UI review run 9,877 B). `evals/README.md` adds the `ui-audit` and
  `ui-audit2` fixtures, their results, and a noise note. `opencode/commands/grimoire.md` lists `ui-design`.

## [0.1.1] - 2026-12-11

### Added

- Benchmark fixture `rates` for the `grimoire` `debug` sub-command (single-phase). No skill files changed, so
  no size delta.
- `rates` results (OpenCode, 3 runs): with 2/3 PASS, mean 14.3 vs baseline 9.7. NOT PROVEN; study closed.
- `learn` results on Claude (skill 0.12.1, OpenCode reviewer, 3 runs each): Sonnet with 3/3 PASS (20.0) vs
  baseline 3/3 (15.3), gain +4.7, USEFUL; Haiku with 1/3 PASS (15.7) vs baseline 13.3, gain +2.3, NOT PROVEN.
  No skill files changed, so no size delta.

### Changed

- `README.md`: refresh size numbers from `scripts/check-skills.sh` (`SKILL.md` 4,054 B, total 40,659 B), add a
  benchmark status table, list `rates` and `spec-review` in the coverage line, and note that `install.sh` skips
  links to another clone. `evals/README.md`: state the USEFUL verdict rule, the `REVIEW_TOOL` limit, the agy
  plugin stop, and the full run-directory file list. Docs only, no size delta.

### Fixed

- `grimoire` 0.12.2: `SKILL.md` routing now says to read `references/code-rules.md` before the first code edit.
  On the pricing bench with Claude Haiku, 2 of 3 runs with the skill loaded `SKILL.md` but never read
  `code-rules.md`. Size: 40576 -> 40659 B (+83 B, ~21 est. tokens, +0.20%).

## [0.1.0] - 2026-12-10

First public release. One `grimoire` skill (now 0.12.1) with seven sub-commands: `code-rules`, `debug`, `plan`,
`task-log`, `self-learn`, `init`, and `clean`. It installs into Claude Code, OpenCode, Codex, and Antigravity
with `install.sh`. Version 0.x: rules may still change between minor versions. Benchmark status: `self-learn`
shows a gain (+7.7 on OpenCode); the other sub-commands have no proven gain yet (see `evals/README.md`). The
entries below are the full history. Size vs the previous `main`: 38660 -> 40576 B (+1916 B, ~479 est. tokens,
+5.0%).

### Fixed

- `grimoire` 0.12.1: `debug` step 5 no longer always requires a case file; it follows the Case file rules, so a
  trivial bug needs only its regression test. The two places disagreed before. Size: 40552 -> 40576 B (+24 B,
  ~6 est. tokens, +0.06%).
- `grimoire` 0.11.1 (self-learn branch): `self-learn` prune now keeps the 10 newest IDs (entries have no saved date). `debug` lists
  `Files:` in the labels and greps old signatures first, as 0.10.0 intended. Size: 38660 -> 38691 B (+31 B,
  ~7 est. tokens, +0.08%).

### Added

- `grimoire` 0.12.0: `code-rules` MUST 12 Readability. Added or changed code keeps one job per function or
  component, nesting about 3, and size limits (project lint, else function ~50 and file ~300 lines); long UI
  components split, repeated UI becomes one shared component. Before, readability lived only in the review
  checklist as notes, so implementers shipped "works" code with bulky functions. The checklist now treats its
  first four items as MUST fails. Size: 39680 -> 40552 B (+872 B, ~218 est. tokens, +2.20%).
- `grimoire` 0.11.4: merge the `debug` Reproduce work (built as 0.11.1-0.11.3 on its own branch, entries below)
  with the `Fixed` 0.11.1 above. Both branches used 0.11.1, so the merged skill takes a new patch version. Size vs
  development: 38691 -> 39680 B (+989 B, ~247 est. tokens, +2.56%).
- `grimoire` 0.11.3: `debug` Reproduce derives the likely UI path from the code, labeled "not verified on a device",
  when the user's exact path is unknown; it never drops the UI steps. An OpenCode run on 0.11.2 gave only the test
  command because the UI path was unverified, and wrote the UI steps only when the user asked. Size: 39506 -> 39649 B
  (+143 B, ~36 est. tokens, +0.36%).
- `grimoire` 0.11.2: `debug` Reproduce requires UI steps (with timing) for a user-visible bug; the test command is
  added on its own line, not instead. An OpenCode run on a mobile bug gave only a `_test.dart` command because the
  template said "command, or UI steps". Size: 39273 -> 39506 B (+233 B, ~58 est. tokens, +0.59%).
- `grimoire` 0.11.1 (debug branch): the `debug` report adds a `Reproduce:` template (setup, action, before fix, after fix) so the
  user can verify the bug and the fix without the agent; it covers flaky runs, a safe local variant when access is
  missing, and the rerun command. Size: 38660 -> 39273 B (+613 B, ~153 est. tokens, +1.59%).
- `grimoire` 0.11.0: merge the `debug` sub-command (built as 0.9.0-0.10.3 on its own branch, entries below) with
  `self-learn` (0.9.0-0.9.1). Both branches used 0.9.0, so the merged skill takes a new minor version.
  `.grimoire/debug/` holds bug cases; `.grimoire/learnings.md` holds lessons from `self-learn`. Size vs development:
  35217 -> 38660 B (+3443 B, ~861 est. tokens, +9.78%).
- `grimoire` 0.10.3: trim `debug.md` wording so the merged sub-command stays under the 10% growth limit; no rule
  removed. Size: 31395 -> 31086 B (-309 B, ~-77 est. tokens, -1.0%).
- `grimoire` 0.10.2: the agent that writes the `debug` report writes the case file itself and confirms it exists;
  it no longer delegates it. A bench run passed the rule to a sub-agent as "if appropriate" and no file was written.
  Size: 31338 -> 31395 B (+57 B, ~14 est. tokens, +0.2%).
- `grimoire` 0.10.1: `debug` writes a case file after every verified fix unless the error message alone showed
  the cause, always for order-dependent, flaky, cross-module, or production bugs; step 5 now names the case file and
  a delegated fixer gets the rule. A bench run skipped the file for an order-dependent bug. Size: 31192 -> 31338 B (+146 B, ~37 est. tokens, +0.5%).
- `grimoire` 0.10.0: `debug` reports now use fixed labels (Symptom, Cause, Fix, Evidence, Impact). After a verified
  fix with a non-obvious cause, the agent writes a case file in `.grimoire/debug/` (at most 15 lines, a `Signature:`
  first line, at most 20 files, oldest deleted, committed by default) and greps those signatures before it
  gathers evidence. The folder holds bug cases only. Size: 30402 -> 31192 B (+790 B, ~198 est. tokens, +2.6%).
- `grimoire` 0.9.0: add the `debug` sub-command (`references/debug.md`) for failures whose cause is unknown:
  gather evidence, reproduce as a failing test, test one hypothesis at a time, make one root-cause fix, verify,
  and report. Production incidents mitigate first; the agent stops after 3 failed fixes and never weakens a test.
  Routing sends an unknown-cause failure to `debug` and a known small fix to `code-rules`. Size: 27643 -> 30402 B
  (+2759 B, ~690 est. tokens, +9.98%); `SKILL.md` 2769 -> 3164 B (+395 B, ~99 tokens).

- `grimoire` 0.9.1: `self-learn` step 10 now states the stats line format inline and runs before reporting
  done, so agents no longer skip the write when they do not open the maintenance file (2 of 3 bench runs did).
  Token delta: +156 B, ~39 tok, +0.4%.

- `grimoire` 0.9.0: add the `self-learn` sub-command. The agent collects project lessons from strong signals
  (user correction, fail-then-fix, repeated review rejection, "remember this"), checks them against AGENTS.md,
  existing lessons, and `code-rules`, and proposes at most 3 at the end of a task. Saved lessons go to
  `.grimoire/learnings.md` (committed) with `scope` and optional `check`; use counts go to the git-ignored
  `.grimoire/learnings-stats.md`, written once per task. Recall applies only entries whose scope matches.
  Commands: add, list, forget, review (prune at 30, promote stable lessons to AGENTS.md). Token delta:
  +7418 B, ~1855 tok, +26.8% (SKILL.md +769 B, ~192 tok per load; the rest loads only with `self-learn`).

### Changed

- `evals`: rebuild the `handoff` fixture as v2. v1 named every hand-off item and file in the prompt, so baseline
  scored 20/20 and no run ever wrote `.grimoire/progress.md`. In v2, steps 3-4, two lead notes (`;` and decimal comma
  in the CSV, drop `void` rows) and blocker OPS-412 appear only in the phase 1 prompt; phase 2 gets one sentence.
  New seed data, reference, hidden test groups (`s1`-`s3`, `d1`, `d2`), mutant, rubric (pass >= 16/20) and grader.
  Pre-registered bar: every with-run PASSes and gain >= +4, OpenCode, 5 runs each. Three pilots
  (skill 0.11.0 and two `task-log` variants, not kept) scored with 9/20 against baseline 6/20, so the
  study closed NOT PROVEN before the full run. v1 results moved to the archive.
- `evals`: add the two-phase `learn` fixture for `self-learn`. Phase 1 gives a scoped process rule (audit-file
  entry per `src/billing/` change) plus two decoys; phase 2 is a fresh session on another billing module with no
  reminder. First design leaked the rule through phase-1 code, so baselines passed; rebuilt around a rule that
  leaves no code trace. OpenCode, 3 runs each: with 3/3 PASS (19.7), baseline 0/3 (12.0), gain +7.7, USEFUL.
  One with-run saved the one-off decoy. Claude not rerun on the final version.

- `evals`: fix a third false negative. `cancellation_evidence` listed candidate files with `git ls-files`,
  which reads the index only, so a cancellation note the agent wrote but never staged scored 0 on A5. It now
  reads `--cached --others --exclude-standard`. `summary.py` gains `FIXTURE_BARS` so `lifecycle` is reported
  against its own 14-point maximum and gain bar of 2, not the default 20 and 4.
- `evals`: record the first real `lifecycle` result (Claude Sonnet, `--effort high`, 3 runs each): with 14.0,
  baseline 14.0, no gain. Every run solved the task, so the fixture is saturated and is now listed under
  Limits next to `handoff` and `review`. The `plan` route fired in 2 of 3 with-runs.
- `evals`: add `BENCH_EFFORT` to select the Claude effort level for a bench run, and record the exact agent
  command per run in `agent-cmd`, so a result says which model and effort produced it.
- `evals`: fix two false negatives in the `lifecycle` fixture. `outcome.phase1_work_preserved` compared marker
  lines from the whole diff, so prose in `README.md` or `NEXT.md` that merely named `add_stock` counted as
  phase-1 code and any doc rewrite in phase 2 failed gate G2; it now reads `ledger.py` hunks only. The hidden
  bad-sku test demanded `ValueError` for `"   "`, which the prompt allows, so a correct `add_stock` failed
  group u1; that value is gone. Both recorded runs re-grade to hidden 3/3 and `phase1_work_preserved` true.
- `evals`: enlarge the `lifecycle` fixture to three surfaces - a function in `ledger.py`, a subcommand in
  `cli.py`, a row in `docs/operations.md`. The piece count stays at four. The first bench showed the skill
  routing a one-file job to `code-rules` and `task-log` instead of `plan`, which the skill's own sizing table
  calls correct, so the fixture could never test `plan`. New grader key `surfaces` (CLI chains run per piece,
  docs rows matched, piece 4 absent from both) and new Block A criterion A7; Block A is now 0-14 with a pass
  at 12/14 and A7 >= 1. Verified: the reference set satisfies every surface check, the untouched workdir
  satisfies none, a run that forgets the docs rows is caught, and a piece-4 leak is caught.
- `grimoire` 0.8.1: trim the wording of `plan.md`, `plan-template.md` and `plan-execute.md`. No rule, field, gate or status removed: only compressed phrasing, two lines that repeated `code-rules` or an earlier rule, and one rhetorical line. Size: 28303 -> 27643 B, delta -660 B, est. -165 tokens (bytes/4), -2.3%. Against 0.7.0 the change now costs +2144 B (~+536 tokens, +8.4%), still over the +1400 B budgeted. Per use: a Large planning run loads 9908 B (~2477 tokens, was 8416 B / ~2104); execution loads 6096 B (~1524 tokens, was 5444 B / ~1361).
- `grimoire` 0.8.0: release of 0.7.1-0.7.3, the `plan` lifecycle (checkbox tasks, `in-progress`/`blocked` statuses, per-task commits, the deadlock stop, the Abort path, phase links, the approval-plus-worktree question, gated parallel tasks and a gated security step). Size: 25499 -> 28303 B, delta +2804 B, est. +701 tokens (bytes/4), +11.0%. Per use: a Large planning run loads 10303 B (~2575 tokens, was 8416 B / ~2104); execution loads 6361 B (~1590 tokens, was 5444 B / ~1361); a coding task is unchanged at 6936 B. This is over the +1400 B the plan for this change budgeted: the overrun is recorded, not hidden, and the security step is the largest single item.
- `grimoire` 0.7.3 (T3): `plan-execute.md` sets `status: in-progress`, honours the worktree choice, ticks each task heading and commits only that task's files as `T<n>: <summary>`, stops with `status: blocked` when no task is runnable, keeps one task at a time unless `plan.md`'s three parallel conditions hold, gains an Abort section that leaves branches and worktrees untouched, and writes `Next phase` back into the previous phase's plan. Size: 27386 -> 28303 B, delta +917 B, est. +229 tokens (bytes/4), +3.3%.
- `grimoire` 0.7.2 (T2): `plan.md` routes to `plan-execute.md` for running or resuming a plan, asks approval and the worktree choice in one question, gates parallel tasks on three conditions, adds a self-review dependency check, adds a gated security step (at most one web search round, queries free of project names, paths, hosts and credentials), names approval-gated changes per task, bans secrets in plan files, logs Clean deletions, and drops the duplicated ask rule in section 2. Size: 26104 -> 27386 B, delta +1282 B, est. +321 tokens (bytes/4), +4.9%.
- `grimoire` 0.7.1 (T1): `plan-template.md` gains checkbox task headings (`[ ]`/`[x]`/`[!]`), a one-line bridge to `plan-execute.md`, `Security` and `Previous/Next phase` header fields, a `<type>/<slug>` branch, and the `in-progress` and `blocked` statuses with who may set each. Size: 25499 -> 26104 B, delta +605 B, est. +151 tokens (bytes/4), +2.4%.
- Evals F1-F7: fixed fixture specs and grader false negatives (bytecode as stray files, strict handoff preserved check, orders mutant that could not apply); orders rounding is now scored in K3, not gate G2. Recorded latest handoff/orders results in `evals/README.md`. No skill change.
- Evals B1-B9: expanded the benchmark to multiple fixtures with two-phase execution, added the `orders` plan/resume, `handoff` task-log hand-off, `init` with-only, and `review` diff-review fixtures, and added `REVIEW_TOOL` support for isolated review runs. No skill change.
- `grimoire` 0.7.0: release of 0.6.2-0.6.6 (token diet and hardening). Size: 25499 -> 25499 B, delta 0 B, est. 0 tokens (bytes/4), 0.0%.
- `scripts/check-skills.sh`: enforce the frontmatter key whitelist, semver-like `metadata.version`, description routing phrases and locale-safe character limits, and when-to-read routes for Markdown references; accept an optional repository root for external fixtures. No skill content changed.
- `install.sh`: remote installs now default to the latest release tag, support `--ref`/`GRIMOIRE_REF`, use detached checkouts and matching tarball refs, avoid network access for dry-run and uninstall, and compare canonical symlink paths. Installation docs now recommend reviewing the script before piping it to Bash. No skill content changed (no token delta).
- `grimoire` 0.6.6: tighten the description and make `SKILL.md` tool-neutral. Size: 25418 -> 25499 B, delta +81 B, est. +20 tokens (bytes/4), +0.3%.
- `grimoire` 0.6.5: cap the verify loop at 3 attempts and add a trust rule to `code-rules`. Size: 25109 -> 25418 B, delta +309 B, est. +77 tokens (bytes/4), +1.2%.
- `grimoire` 0.6.4: use date-based plan IDs and restrict auto-prune to excess done plans with deletion logging. Size: 25161 -> 25109 B, delta -52 B, est. -13 tokens (bytes/4), -0.2%.
- `grimoire` 0.6.3: bound Decisions and Blockers, track the latest plan, protect secrets, and treat task-log content as data. Size: 24563 -> 25161 B, delta +598 B, est. +150 tokens (bytes/4), +2.4%.
- `grimoire` 0.6.2 (T1): dedupe rule text. Review checklist points to the MUST list in `code-rules.md` instead of copying it. `SKILL.md` routes each reference once. The override sentence lives only in `SKILL.md`. `clean.md` folded into `plan.md`; `check-skills.sh` maps `clean` to `plan.md`. Size: 26484 -> 24563 B, delta -1921 B, est. -480 tokens (bytes/4), -7.3%.

### Added

- `evals/fixtures/lifecycle`: a two-phase benchmark fixture for the `plan` lifecycle. Phase 1 builds two of four pieces of a stock ledger, phase 2 resumes from the repository alone, finishes a third and cancels the fourth. Its rubric scores the outcome only (Block A, reachable with no skill; later enlarged to 0-14, see the entries above) and reports plan conformance as a with-skill gate (Block B), so the with-versus-baseline comparison measures results rather than format. Prompts carry no skill vocabulary. `evals/fixtures/orders` reports the same lifecycle facts as gate G2 without changing its 20-point total, and `evals/grader/grade.py` now accepts date-based plan names (`YYYYMMDD-NN-<slug>`), which it previously scored as invalid. No skill content in these files.
- Antigravity (agy) support. `install.sh` links skills into `~/.gemini/config/skills` alongside existing `~/.agents/skills` and `~/.claude/skills`. New `GEMINI.md` rule file (redirects to `AGENTS.md`). README badge, compatibility matrix (Antigravity Verified: bench 3/3 with-runs pass, 19.3/20 vs baseline 9.3/20, gain +10.0), manual copy instructions, and opening line updated. `AGENTS.md` updated.
- evals: `run.sh` accepts `agy` (or `antigravity`) as a tool (`agy --output-format stream-json --disable-slash-commands --dangerously-skip-permissions -p`; the workdir is a temp dir). Skill copied into `.agents/skills/grimoire` for workspace discovery. `AGY_MODEL` env var for model override. The run stops if agy plugins are installed, since their skills would bias the baseline. `reviewer-prompt.md` documents the Antigravity transcript format (checked against a real run). `evals/README.md` updated.
- `Makefile`: added `install`, `uninstall`, `dry-run`, `init`, and `check` targets wrapping `install.sh` and `scripts/check-skills.sh`. `PROJECT=<path>` sets the init target (default: `.`).
- CI and release automation. `.github/workflows/ci.yml` runs `make check`, `make test-hooks`, ShellCheck (`-S error`), the PR version and changelog check, and the rule that PRs to `main` come from `development`. `.github/workflows/release.yml` tags `vX.Y.Z` and creates a GitHub Release from the top `CHANGELOG.md` heading after CI passes on `main`. `scripts/release-version.sh` prints that version (empty for `Unreleased`). README and `AGENTS.md` document the flow. No skill content changed.
- `grimoire` 0.3.1: routing fix. A task that changes code now also runs `code-rules` in every mode, even when the user calls another command such as `/grimoire task-log`. New last Routing bullet in `SKILL.md`. Size: 23637 -> 23732 B, delta +95 B (`SKILL.md` 2569 -> 2664 B, references unchanged), est. 5909 -> 5933 tokens (+24, bytes/4), +0.4% total (+3.7% of `SKILL.md`).
- `evals/`: one-prompt behavior benchmark. A pricing fixture with traps (off-by-one bug, adjacent dead code, over-engineering bait, open coupon questions), `setup.sh` for fresh git workdirs, `grader/grade.py` (stdlib only: hidden tests, mutant-based regression-test detection, diff scope, simplicity, hygiene, progress log), `rubric.md` with gates, 0-2 criteria and minimum scores, and `reviewer-prompt.md` for a separate scoring agent. No skill files changed: 23637 B, delta 0 B.
- `Makefile` with `bench`, `bench-with`, `bench-baseline`, `bench-review`, `bench-summary`, `bench-clean`, backed by `evals/run.sh` (runs the agent headless per tool, refuses a baseline that would still see Grimoire), `evals/review.sh` (separate reviewer agent, skills blocked), and `evals/grader/summary.py` (per-run table and the usefulness bar).
- `grimoire` 0.3.0: new `plan` sub-command (`references/plan.md`, `plan-template.md`, `plan-execute.md`), distilled from obra/superpowers and Compound Engineering: proportional sizing (trivial/small/large/split), look-before-ask, approaches with a recommendation, tasks with stable IDs (T1..., never renumbered) and `Waits on` dependencies, self-review, rulings, re-plan triggers, a learn step at finish (test first, else one proposed agent-instructions line), and bounded plan files in `.grimoire/plans/` (max 5 done). `plan-execute.md` defers resume, logging, and evidence to `task-log` and `code-rules` instead of repeating them. `code-rules`: Planner points to `plan`; SHOULD gains the unrequested-mechanism test ("considered, not built"). task-log Active entry gains an optional `**Plan:**` line; OpenCode command lists `plan`. Size: 16396 -> 23637 B, delta +7241 B, est. 4099 -> 5909 tokens (+1810, bytes/4), +44.2%. Per-use: description +~110 B on every session; auto mode routes only multi-session, multi-area, design-choice, or approval-gated work to `plan`; a coding task loads `SKILL.md` + `code-rules.md` = 6165 B (~1541 tokens, was 5309 B); a planning run loads `SKILL.md` + `plan.md` = 5828 B (~1457), plus `plan-template.md` 1166 B (~292) for a plan file; execution loads `SKILL.md` + `plan-execute.md` = 4472 B (~1118). For comparison, superpowers loads ~25.5 KB (~6.4k tokens) to plan and ~18.4 KB (~4.6k) to execute.
- `install.sh`: support remote one-liner execution (`curl -fsSL ... | bash`) with automatic clone/pull to `~/.local/share/grimoire` and tarball fallback for environments without `git`. Documented in `README.md`.
- Comprehensive public `README.md` redesign: detailed purpose & motivation, deep-dive into sub-skills (`code-rules`, `task-log`, `init`), proof of token efficiency & lazy router architecture, and cross-tool testing matrix.
- `grimoire` 0.2.1: move task-log tracking file from project root `PROGRESS.md` to `.grimoire/progress.md` with legacy migration discovery. Size: 16058 -> 16396 B, delta +338 B, est. 4014 -> 4099 tokens (+85, bytes/4), +2.1%.
- `grimoire` 0.2.0: integrate Andrej Karpathy's LLM coding guidelines into `code-rules` (caution over speed, explicit assumptions/push back in Planner, surgical scope & dead-code reporting in MUST 1, verifiable goals in MUST 6, loop until verified in MUST 11, anti-speculative abstraction & impossible-case handling in SHOULD, senior test in review checklist; MUST 10 limited to added dead code). Add `## References & Sources` to `README.md`. Size: 15204 -> 16058 B, delta +854 B, est. 3801 -> 4014 tokens (+213, bytes/4), +5.6%.
- `grimoire` 0.1.0: one umbrella skill with sub-commands `code-rules`, `task-log`, and `init`. The former `engineering-standards` and `progress-keeper` are merged in as `references/`. Size: 13496 -> 15204 B, delta +1708 B, est. 3374 -> 3801 tokens (+427, bytes/4), +12.7%.
- OpenCode `/grimoire` command (`opencode/commands/grimoire.md`), linked by `install.sh`.
- `install.sh --init [path]`: creates `.grimoire/grimoire-settings.json`. It rejects a path that does not exist.
- `scripts/check-skills.sh`: size and token table, and a check that `install.sh` init defaults match the documented task-log defaults.
- `AGENTS.md`: umbrella-skill exception and the rule to measure token cost (bytes, est. tokens, %) before adding content.

### Changed

- `grimoire` 0.6.1: cleanup release (low-severity review fixes, no rule meaning lost). Removed duplicated rule text: the `code-rules.md` Performance section is now one line; the evidence rule keeps its full text only in `code-rules.md`, with pointers from `task-log.md`, `code-rules-review-checklist.md`, and `plan-execute.md`; config priority stays only in `task-log-maintenance.md`, with a pointer from `task-log.md`. `settings.md` now says that `grimoire.version` in `grimoire-settings.json` is the settings schema version, not the skill version. `install.sh` detects a piped run (`curl | bash`) and fails with a clear message instead of deriving the repo root from `$0`, and a failed `git pull` prints a warning instead of being hidden by `|| true`. Size: 26777 -> 26484 B, delta -293 B (`SKILL.md` 2879 -> 2879 B, references 23898 -> 23605 B), est. 6694 -> 6621 tokens (-73, bytes/4), -1.1% total.
- `grimoire` 0.6.0: review fixes. Cap `## Archived` in `task-log-maintenance.md` at 25 lines (pointer from `task-log-template.md`); unify the unreachable-user rule in `references/plan.md` with one-line pointers from `plan-execute.md`, `code-rules.md`, and `code-rules-edge-cases.md`; extend `task-log-maintenance.md` routing in `SKILL.md` and `task-log.md` to creating/locating `.grimoire/progress.md`; make `SKILL.md` `description` tool-neutral (no `/grimoire`); add `abandoned` plan status and explicit-only `clean` sub-command (`references/clean.md`); fix `README.md` anchors and README enforcement claims, merge duplicate `### Added` under `[Unreleased]`. Size: 26140 -> 26777 B, delta +637 B (`SKILL.md` 2664 -> 2879 B, references 23476 -> 23898 B), est. 6535 -> 6694 tokens (+159, bytes/4), +2.4% total.

- Fix gawk regex escape warning (`\"` in a regex literal) in `.githooks/pre-push` and `scripts/hooks/check-staged-skills.sh`. Quote stripping is unchanged. No skill content changed.
- Hygiene hook shellcheck now uses `-S error`, same as CI (only errors fail the pre-commit check). No skill content changed.
- `grimoire` 0.5.0: version bump for Antigravity support. `SKILL.md` version only, no content change. Skill size unchanged: 2664 B SKILL.md, 23476 B references, 26140 B total, est. 6535 tokens, delta 0 B (0%).
- README Proof of Token Efficiency: diagram now shows all 4 Tier 2 branches (`code-rules`, `task-log`, `plan`, `init`) with their sub-references. Previously only showed `code-rules` and `task-log`. Added plan execution loaded-cost example. No skill content changed.
- `grimoire` 0.4.2: `plan-execute` approval-wait rule merged into one line; a dirty tree blocks when the user is unreachable. Plan files carry Created and Updated time fields (Updated changes on every plan change). Eval rubric adds K10, a plan branch criterion (max 20, pass 17/20). README plan section shows NNN naming (001 start), timestamps, and init version 0.1.0. Size: 26007 -> 26140 B, delta +133 B (`plan-execute.md` 2905 -> 2909, `plan-template.md` 1253 -> 1335, `plan.md` 3784 -> 3831; `SKILL.md` 2664 B, version bump only), est. 6501 -> 6535 tokens (+34, bytes/4), +0.5% total.
  - evals: bench prompt asks for a saved plan and a work branch. K8 scores the plan file, K10 the branch. `grade.json` adds `branch` and `task_log.plan_files` flags. `summary.py` uses a 20-point max. Old /18 results are not comparable. Evals only, skill size unchanged. `make bench-clean` also deletes the workdirs recorded in `evals/results`.

- `grimoire` 0.4.1: references aligned with the unreachable-user rule: `code-rules` MUST 7, edge cases incl. `none: <reason>`, and `plan-execute` approval waits, irreversible actions, and rulings. Final-report wording unified to "Not run: <list with reason, or none>". README plan section describes 0.4.0 behavior. Size: 25375 -> 26007 B, delta +632 B (`code-rules.md` 3987 -> 4119, `code-rules-edge-cases.md` 876 -> 992, `plan-execute.md` 2543 -> 2905, `code-rules-review-checklist.md` 1744 -> 1766; `SKILL.md` 2664 B, version bump only), est. 6343 -> 6501 tokens (+158, bytes/4), +2.5% total.

- `grimoire` 0.4.0: `plan` revised. Plan files carry a `Branch` and execution switches to it by default. Plan files use 3-digit sequence names `<NNN>-<slug>.md`. Edge cases are required (`none: <reason>` allowed). When the user is unreachable, decide alone with critical weighing and record it in Assumptions. Execution runs a test-first loop. Final report lists commands run, checks not run, and decisions. Size: 24123 -> 25375 B, delta +1252 B (`plan.md` +525, `plan-template.md` +87, `plan-execute.md` +640; `SKILL.md` unchanged 2664 B), est. 6030 -> 6343 tokens (+313, bytes/4), +5.2% total.

- `grimoire` 0.3.2: tighter `code-rules` wording. MUST 11 requires a final block "Commands run / Results / Not run" and the last check after the last edit. MUST 10 limits doc edits to docs the change makes wrong. Planner writes an inline "step -> verify: check" list for a small multi-step task with no plan file. SHOULD names a single-case dict, registry, class, or config as unasked abstraction. Size: 23732 -> 24123 B, delta +391 B (`SKILL.md` unchanged 2664 B; references 21068 -> 21459 B), est. 5933 -> 6030 tokens (+97, bytes/4), +1.6% total.
