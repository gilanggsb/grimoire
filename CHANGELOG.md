# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Each skill has its own version in `metadata.version`.

## [Unreleased]

`grimoire` 0.14.2 -> 0.15.3. Skill token delta: 54702 -> 57656 B (+2954 B, ~738 est. tokens, +5.4%).

### Added

- `evals`: new `plan` fixture `tickets`. The agent adds partial refunds to a small ticketing CLI: a new command, fee
  rules, seats back on sale, and two report lines, across five modules and the README. The prompt is neutral (no
  plan, branch, or progress request). Three traps sit in code the change reuses: `money.pct` truncates (the fee must
  round half up), a group discount means a ticket is not worth the list price (`money.split` shares), and the report
  sums bookings by date (a refund must not change past sales). Hidden tests drive the CLI only, so any design passes.
  Gates G1-G2 and K1-K7 (18 points) are objective, K8 (edge tests) is scored by the reviewer; pass >= 17/20. Plan
  format is reported, never scored. `grader.py --self-check`: reference 18/18, fee or share mutant 15, past-sales
  mutant 12, all three 8, seeded 0 (v1; see Changed for v2). Skill files unchanged (0 B).

### Changed

- `evals`: harden `tickets` again (v3), in place of v2. Two Claude Haiku v2 batches (2026-12-17, run in other
  sessions, results not pushed) gave with 19.3 vs baseline 19.7 and with 19.7 vs baseline 20.0: all 12 runs passed
  every hidden test and opened both `docs/` files, and no with-run loaded `plan`. v3 keeps the doc rules and adds four
  traps in code the change reuses: `money.round_pct` rounds half to even, `inventory.release` leaves the new `sold_out`
  flag set, v1 files have no event `cancelled` key, and `bookings.book` sends a `notify.receipt` that a refund must
  send too (new `outbox` command, schema 3). The README no longer points to `docs/`. K1-K9 objective (17), K10 edge
  tests by the reviewer (3), pass >= 19/20; a pilot gate (3 baseline runs, objective mean <= 12.0, at most 1 could
  pass) is set before any run. `grader.py --self-check`: reference 17/17, each single-trap mutant 15 or lower, docs-only
  run 9, seeded 0. New with-only `tickets-explicit` names the `plan` sub-command and reuses the `tickets` grader; its
  self-check fails if its workdir copy drifts. `evals/evidence-tickets.md` holds the v2 per-run scores. Skill files
  unchanged (0 B).
- `evals`: harden `tickets` (v2). The v1 Haiku batch saturated (with 20, 20, 20, baseline 20, 20, 19) and never
  loaded the skill: the prompt named each rule next to the code that broke it. v2 states only the feature in the
  prompt and puts four rules in the workdir's `docs/`: fee rounding half up, an append-only ledger with corrections
  dated the day they happen, separate `return` 4100 and `fee` 4200 export entries that sum to the report's `net`, and
  old data files (schema v1, v2) that must keep working. New `ledger.py`, `export.py`, and store migrations. Each trap
  is worth 3 points and the pass bar is 18/20, so missing any one fails. `grader.py --self-check`: reference 18/18,
  each single-trap mutant 15 or lower, seeded 0.
- `evals`: grader fixes found in that batch (no score changed). `tickets` G1 matches skip markers on code only, not
  comments or names; the grader's copy keeps JSON files that tests read; seeded assertions compare by syntax tree,
  so splitting one over two lines no longer counts as a change. `summary.py` prints `-` for columns a fixture does
  not report. `reviewer-prompt.md` marks G1 N/A for baseline only when G1 checks skill use, and reads plan files and
  branches for K8 and K10 only when the rubric uses those defaults.

### Removed

- `evals`: retire the `plan` fixtures `orders` and `lifecycle`, with their results, the `lifecycle` gain bar in
  `summary.py`, and their rows and sections in `evals/README.md`. The `orders` prompt told the baseline to save a plan,
  use a branch, and track progress, so it measured the prompt more than the skill; `lifecycle` was saturated (every
  run 14/14). `plan` has no gain bench until a new fixture lands. Skill files unchanged (0 B).

### Fixed

- `grimoire` 0.15.3: a Split plan says who plans the next phase, so a weaker agent never designs one alone and a long
  run still goes end to end. New template line `Next phase by: planner | self`. With `planner` (the default), the
  planner writes every phase file up front, linked by `Previous phase` and `Next phase`, and one approval sets them all
  to `approved`. With `self`, the agent that planned runs every phase and plans each when the one before it ships. New
  Finish step 6 in `plan-execute.md`: run the `Next phase` file if it exists; else plan the next phase only with
  `self`, otherwise stop and report `Next: plan phase <n>`. Lets an unattended loop (such as a tool's goal mode)
  finish every phase without a stop per phase. Size: `plan-execute.md` 4473 -> 4791 B (+318 B), `plan.md` 7186 ->
  7352 B (+166 B), `plan-template.md` 2067 -> 2165 B (+98 B), +582 B total (~146 est. tokens, +1.0%). Not
  benchmarked yet.
- `grimoire` 0.15.2: guards for a plan written by one model and run by a weaker one. Contract (MUST) in
  `plan-execute.md`: a task's Interface, Reuses, Test, and Verify lines bind the implementer; no test or Verify
  expected result is deleted, weakened, or rewritten to pass, in the loop, a Ruling, or a Re-plan, without the user's
  approval (unreachable: mark `[!]`, `blocked`). New task-loop step 2: grep every existing path and `path:symbol` the
  task names before coding; a missing one is never invented, the task stops. Plans name existing code as
  `path:symbol` (task rule, self-review Names, template `Reuses`). Finish step 1 reruns the Verify command of every
  `[x]` task and reopens any mismatch; a separate reviewer runs it when there is one. Per-ticket files were
  considered, not built: the loop already reads only the header and one task, and one file keeps task status in one
  place. Size: `plan-execute.md` 3758 -> 4473 B (+715 B), `plan.md` 7101 -> 7186 B (+85 B), `plan-template.md` 2069
  -> 2067 B (-2 B), +798 B total (~199 est. tokens, +1.4%). Not benchmarked yet.
- `grimoire` 0.15.1: `plan` is easier for weaker models to follow. Steps 1-6 run in order and each ends with a fixed
  `Output` line (`Size:`, `Reuses:` or `Assumptions:`, `Approach:`, the tasks, `Self-review:`, `Plan:`). Sizing uses
  concrete rules, checked from Split down to Trivial: Large is more than 3 files or 5 steps, a later session, 2 or more
  designs, or a dependency, public API change, or migration. The unreachable-user rule no longer blocks on a plan that
  is "still `draft`" (every new plan is): the agent approves the plan itself and records it in `Assumptions`; a
  dependency, public API change, migration, or data or history deletion goes on `Open` and only its task waits; a dirty
  tree still blocks. New `Reuses` rule and template line: each task names the existing functions it calls and the edge
  each must survive, with a failing test first when one already breaks a requirement (the rounding trap in the retired `orders`
  fixture, where every Haiku hidden-test failure happened). Self-review checks it with the risks; "one reasonable thing" and "proportion" became
  concrete checks. `plan-execute.md` writes out the parallel-task conditions and the evidence rule instead of pointing
  to other files. Size: `plan.md` 6379 -> 7101 B (+722 B), `plan-template.md` 2003 -> 2069 B (+66 B),
  `plan-execute.md` 3750 -> 3758 B (+8 B), +796 B total (~199 est. tokens, +1.4%). A Large planning run loads 796 B
  more. Not benchmarked yet.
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

- `ui-audit2` and `ui-audit2-explicit` graders: the finding splitter now also starts a finding at a line that begins
  with `path:line` or a table row. Before, a REVIEW.md with no list markers counted as one finding (run scored 6/20 for
  one credited issue). Scores of earlier `ui-audit2` runs are affected.
- `ui-audit2` answer key: `P-VIEW` cites lines 8 and 15-18, the state and the nav that shows it.
- `ui-audit2` graders report a `lenient` field (file and keyword only, no line check). It is diagnostic and not scored.
- Docs: `docs/skills/ui-design.md` now reports the `ui-design` review path as PROVEN on Claude Sonnet when called by name (`ui-audit2-explicit`: 3/3 PASS, +6.0) and borderline on Claude Haiku (+3.7 on 3 runs,
  +5.6 on 5 runs). No skill text changed: 0 B skill delta.

### Added

- `evals/README.md` and `evals/evidence-handoff.md`: `task-log` is PROVEN on Claude Sonnet when called by name
  (`handoff-explicit` 3/3 PASS: 16, 16, 20; `handoff` baseline 0/3: 5, 6, 6; gain +11.7; skill 0.15.0, reviewer Sonnet).
  README and `docs/skills/task-log.md` report it. No skill text changed by this entry.
- Benchmark fixture `handoff-explicit`: the `handoff` task with a phase 1 prompt that names the `task-log`
  sub-command. Phase 2 is unchanged. Run it in `with` mode only and compare against `handoff` baselines.
- `evals/evidence-ui-audit2.md`: per-run scores for `ui-audit2-explicit` (Sonnet 3 runs, Haiku 3 and 5 runs) and the
  `ui-audit2` baselines.
- `evals/README.md`: results for `ui-audit2-explicit` (Sonnet PROVEN; Haiku PROVEN on 5 runs with a thin margin, not on 3).

## [0.2.0] - 2026-12-14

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
