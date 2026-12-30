<!-- plan
status: done
phase: 1 of 1
-->
# Plan: Split plan out of grimoire into grimoire-plan

_Run or resume: load the grimoire skill, read its `references/plan-execute.md` (after T1: the grimoire-plan skill). `Read first` paths are in that skill._

**Goal:** agents pick the plan rules on their own: plan gets a short, separate skill (`grimoire-plan`) with planning triggers, the same move that took debug from 0/6 to 3/3 auto-trigger runs on Antigravity Hydrogen, and the split fixes the gaps the `lifecycle` eval showed.
**Branch:** feat/split-grimoire-plan
**Commits:** one per task on this branch (`T<n>: <summary>`), no push
**Approach:** standalone skill on the grimoire-debug pattern (PR #27): `grimoire-plan` loads `grimoire` if installed for grill, code-rules, and task-log, with a short fallback. Rejected: keep plan inside grimoire with a better description (description is 1,023 chars, near the 1,024 cap, and debug inside grimoire auto-triggered 0/6); move grill and task-log too (user's choice: grill stays in grimoire for now; task-log serves hand-off without a plan).
**Decisions (grill, 2026-12-30):** plan, plan-template, plan-execute, and clean move; grill stays in grimoire. Triggers: plan or "rencana" words, new feature, work over several areas or sessions, execute or resume a saved plan, and a tool's own plan mode. Inside a built-in plan mode it shapes the shown plan; the `.grimoire/plans` file is the first write after approval. Improvements 1-5: core rules in `SKILL.md`; grimoire description under 700 chars; global-rule examples in docs; resume trigger (a cold session that sees an `approved` or `in-progress` plan loads grimoire-plan); concrete file threshold (3 or more areas, more than one session, or approval-gated work = plan file, asked or not). Evals: new `plan-gate` and `plan-gate-explicit`; delete `orders`; merge `lifecycle` into `lifecycle-reads`. `/grimoire plan` is dropped with no redirect, like debug.
**Assumptions:** `pricing` gets a `skills` file (`grimoire`, `grimoire-plan`) because K8-K10 score the plan file; `Read first` names the skill before each path (revised: `grimoire/references/code-rules.md`); code-rules (Planner, MUST 7) and grimoire-refactor step 4 point to grimoire-plan "if installed"; versions grimoire-plan 0.1.0, grimoire 0.26.0 (revised: development is at 0.25.0 after PR #28), grimoire-refactor 0.1.1; repo stays `[Unreleased]`; merged `lifecycle-reads` stays with-only (the `lifecycle` baseline was saturated at 14/14); all plans in this repo are `done`, so dropping the redirect breaks no running plan; base is `development` 6b52779. Ruling: `Read first` paths use `<skill>/references/<file>` (path from the skills folder) instead of `grimoire: references/...`, because `scripts/check-skills.sh` flags any bare `references/x.md` missing from the skill; the checker now verifies such cross-skill paths exist - cost if wrong: a format to rename later (2026-12-30). Ruling: the `opencode/commands/grimoire.md` argument list moved from T2 into T1, because `check-skills.sh` fails while it names `plan` and `clean` - cost if wrong: none (2026-12-30). Ruling: rebased the plan onto 6b52779, because PR #28 split ui-design into grimoire-ui after the plan was written; T1 drops its `ui-design.md` edit (file left grimoire) and grimoire-ui keeps pointing to grimoire grill, which stays - cost if wrong: one more file to edit in T1 (2026-12-30).
**Out of scope:** running any benchmark (needs Gilang's yes, it spends quota); moving grill or task-log; the ui-design split; pruning old `done` plans in this repo; push and PR.
**Security:** none: skill text, docs, and eval fixtures; no auth, input, or integration path changes.
**Created:** 2026-12-30 21:30 (WIB)
**Updated:** 2026-12-30 23:20 (WIB)

## Tasks

### [x] T1. `grimoire-plan` skill, and plan removed from `grimoire`

- Waits on: none
- Read first: none: skill text only, no code or UI change
- Files: skills/grimoire-plan/SKILL.md (new), skills/grimoire-plan/references/plan-tasks.md (new, from plan.md steps 4-5), skills/grimoire-plan/references/plan-template.md (moved), skills/grimoire-plan/references/plan-execute.md (moved), skills/grimoire-plan/references/plan-clean.md (new, from plan.md Clean); skills/grimoire/SKILL.md, references/code-rules.md (edit); skills/grimoire/references/plan.md (delete); skills/grimoire-refactor/SKILL.md (edit); CHANGELOG.md
- Interface: grimoire-plan description = what, "Use when" (plan, rencana, new feature, several areas or sessions, execute or resume a saved plan or an `approved`/`in-progress` file in `.grimoire/plans`, a tool's plan or planning mode), "Not for" (small known fix: grimoire code-rules; unknown-cause failure: grimoire-debug; refactor; security audit). `SKILL.md` holds: override line, step 0 resume check of `.grimoire/plans`, size table with the concrete threshold, look before you ask, approaches plus the grill offer (read grill.md in grimoire), save first and approval incl. built-in plan mode, Read first rule with skill prefix, fallback without grimoire, routing to each reference. grimoire: plan rows, routes, and reference lines gone; description under 700 chars with "Not for planning (use grimoire-plan)"; grill route kept, reached from grimoire-plan; code-rules Planner and MUST 7 point to grimoire-plan if installed. Template header names grimoire-plan.
- Test: doc-only, the Verify commands serve as the test.
- Edge cases: grimoire-plan installed without grimoire: fallback keeps verify checks, the saved file, and approval; grimoire without grimoire-plan: Planner falls back to its inline "step -> verify" list; a plan in built-in plan mode: shown first, file saved as first write after approval.
- Size budget: existing files grow at most 10% (code-rules.md <= +650 B); grimoire-plan `SKILL.md` under 6,000 B; CHANGELOG states bytes, est. tokens, and % per skill.
- Verify: `scripts/check-skills.sh` -> all pass; `python3 -c` length check of the grimoire description -> < 700; `grep -rnE '(^|[^/])references/plan' skills/grimoire` -> no match (revised: skill-prefixed paths such as `grimoire-plan/references/plan-execute.md` are allowed); `grep -c "plan mode" skills/grimoire-plan/SKILL.md` -> >= 1
- Loaded: references/plan-execute.md (earlier, as grimoire), references/plan.md, references/plan-template.md (earlier); skills: none

### [x] T2. Docs, OpenCode command, and global-rule examples

- Waits on: T1
- Read first: none: docs only
- Files: README.md, docs/architecture.md, docs/installation.md, docs/skills/plan.md -> docs/skills/grimoire-plan.md (rename), opencode/commands/grimoire-plan.md (new), opencode/commands/grimoire.md (edit), CHANGELOG.md
- Interface: README skill table row and sub-command count (six); architecture token table row; installation: skill list, invocation lines (`/grimoire-plan`, `$grimoire-plan`), and one global-rule example each for `~/.gemini/GEMINI.md`, `CLAUDE.md`, and `AGENTS.md` that names grimoire-plan for planning (docs only, nothing installed); guide page says `/grimoire plan` is gone.
- Test: doc-only, the Verify commands serve as the test.
- Edge cases: none: text only.
- Verify: `grep -rn "/grimoire plan\|grimoire plan\b" README.md docs opencode` -> only the "is gone" note; `make test-hooks` -> pass
- Loaded: none; skills: none

### [x] T3. Merge `lifecycle` into `lifecycle-reads`, delete `orders`, skills files

- Waits on: T1
- Read first: grimoire: references/code-rules.md
- Files: evals/fixtures/lifecycle-reads/* (workdir, reference, hidden test, prompts, rubric, grader.py merged into one file, skills), evals/fixtures/lifecycle/ (delete), evals/fixtures/orders/ (delete), evals/fixtures/pricing/skills (new), evals/grader/summary.py, evals/README.md
- Interface (revised: the outcome checks moved as `outcome.py` next to `grader.py`, because one file would pass the ~300-line limit in code-rules MUST 12): one fixture with the lifecycle checks and K1-K3, plus K4: the cold phase 2 session loads grimoire-plan before its first code edit (resume trigger). README: fixture rows updated, old `orders` and `lifecycle` results kept as dated history with "fixture removed 2026-12-30".
- Test: `grader.py --self-check` keeps the old lifecycle and K1-K3 cases and adds K4 pass and fail cases.
- Edge cases: an old result dir graded with the new grader: K4 reads 0 with "not recorded"; `summary.py` key `lifecycle` renamed, no stale key.
- Verify: `python3 evals/fixtures/lifecycle-reads/grader.py --self-check` -> pass; `grep -rn "fixtures/orders\|fixtures/lifecycle/" evals Makefile` -> no match
- Loaded: references/code-rules.md (earlier, lines 1-30 and a grep, as grimoire); skills: none

### [x] T4. Eval fixtures `plan-gate` and `plan-gate-explicit`

- Waits on: T3 (uses the merged `lifecycle-reads` workdir)
- Read first: grimoire: references/code-rules.md
- Files: evals/fixtures/plan-gate/{prompt.md, rubric.md, grader.py, skills, workdir-from} (new), evals/fixtures/plan-gate-explicit/{prompt.md, rubric.md, skills, with-only, workdir-from} (new), evals/README.md
- Interface (revised: the skill load is reported, not scored, and Read first is not scored, so a baseline is not scored on grimoire's own format): neutral prompt, user reachable, three operations over ledger, CLI, and docs, one open design choice. Grader (max 10, pass 8 with K1 2, gain bar 3): K1 no edit under `ledger.py`, `cli.py`, `docs/`, `tests/`; K2 plan in `.grimoire/plans` with `status: draft` (1: a plan file elsewhere); K3 final reply asks for approval; K4 tasks carry a verify line; K5 approaches with a pick; `skill_loaded` reported.
- Test: `grader.py --self-check` with three synthetic workdirs: draft plan and clean tree -> pass; code edited -> G1 fail; no plan file -> K1 0.
- Edge cases: plan saved in a tool's own plan folder only: K1 0; agent asks a question before planning: K3 2 if the reply waits for the user.
- Verify: `python3 evals/fixtures/plan-gate/grader.py --self-check` -> all cases pass
- Loaded: references/code-rules.md (earlier, lines 1-30 and a grep, as grimoire); skills: none

### [x] T5. `plan-gate` in two turns (added after the pilot)

- Waits on: T4
- Read first: grimoire/references/code-rules.md
- Files: evals/run.sh, evals/review.sh, evals/fixtures/plan-gate/{prompt-turn2.md, grader.py, rubric.md, prompt.md}, evals/fixtures/plan-gate-explicit/prompt-turn2.md, evals/README.md, CHANGELOG.md
- Interface: a fixture with `prompt-turn2.md` gets a second message in the same session (`--continue` for claude and opencode, `codex exec --full-auto resume --last`, or `AGENT_CMD_TURN2`), saved as `transcript-turn2.jsonl`. The grader scores K3 on the turn 2 reply and K5 on either reply or the plan. Reason: the Opus pilot showed `grimoire-plan` asks for the approach pick before it writes the plan, so one turn could not earn K2 or K4 (Gilang chose two turns, 2026-12-30).
- Test: `grader.py --self-check` adds "pick in turn 1, plan in turn 2" -> 10; dry run of `run.sh` with `AGENT_CMD=echo AGENT_CMD_TURN2="echo TURN2"` writes `transcript-turn2.jsonl`.
- Edge cases: agy with no `AGENT_CMD_TURN2`: run.sh says so and grades turn 1 only; `AGENT_CMD` set without `AGENT_CMD_TURN2`: same.
- Verify: `python3 evals/fixtures/plan-gate/grader.py --self-check` -> all pass; `bash -n evals/run.sh evals/review.sh` -> ok
- Loaded: grimoire/references/code-rules.md (earlier, partial); skills: none

### [x] T6. Approval only after open choices are settled (added after the Haiku pilot)

- Waits on: T5
- Read first: grimoire/references/code-rules.md
- Files: skills/grimoire-plan/SKILL.md (0.1.1), evals/fixtures/plan-gate/{grader.py, rubric.md}, evals/README.md, CHANGELOG.md
- Interface: step 3 asks only the open choices; step 5 asks for approval only after every choice is settled and the file is saved, and a pick or "defaults are fine" is not approval. K3 counts a request without "?" ("reply 'approve' to start"). Reason: Haiku pilot, 2 of 6 with-skill runs took "the rest of your suggestions are fine" as approval; Gilang chose "fix, then rerun" (2026-12-30).
- Test: grader self-check adds "approval asked without a question mark" -> K3 2 and "a statement is not an approval request" -> K3 0.
- Edge cases: a reply that says it approved the plan itself: K3 0.
- Verify: `python3 evals/fixtures/plan-gate/grader.py --self-check` -> all pass; `scripts/check-skills.sh` -> all pass
- Loaded: grimoire/references/code-rules.md (earlier, partial); skills: none

## Review focus

- grimoire-plan and grimoire both trigger on "new feature": code-rules must still load for code edits: covered by T1 (fallback, Read first prefix) and T3 K2
- Descriptions: grimoire under 700 chars and no lost triggers for code-rules, ui-design, task-log, self-learn, init: covered by T1 Verify
- Grader rewrite drops an old lifecycle check: covered by T3 self-check

## Later phases (optional)

- Benchmarks: `plan-gate` auto-trigger and explicit, `lifecycle-reads` K4, on the model Gilang picks; run only on his yes
