<!-- plan
status: done
phase: 1 of 1
-->
# Plan: Read-first files and a load record per plan task

_Run or resume: load the grimoire skill, read its `references/plan-execute.md`. `Read first` paths are in that skill._

**Goal:** agents that execute a plan stop skipping grimoire parts such as `code-rules`: each task names the grimoire files to read first, and each finished task records what was actually loaded, so a miss is visible.
**Branch:** feat/plan-read-first
**Commits:** one per task on this branch (`T<n>: <summary>`), no push
**Approach:** a `Read first` line per task plus a `Loaded` line written when the task closes - works in every tool because it lives in the plan file, which any session or tool reads. Rejected: one read-list in the plan header (per-task was the user's choice; a doc-only task should not load code-rules); record in commit trailers (invisible in the plan, where reviewers look); record in `.grimoire/progress.md` (task status lives only in the plan).
**Assumptions:** paths are written relative to the grimoire skill folder (`references/code-rules.md`), because only grimoire files are listed (user's choice); a file is re-read once per session, not once per task, to save tokens (a new session reads it again); `Loaded` also names other skills used, because the user asked which skills were called; every `Read first` path is a file SKILL.md already routes, so references stay one level deep from SKILL.md (agentskills.io spec); Ruling: T1 and T2 share one commit, because the pre-commit hook needs a version bump and CHANGELOG byte delta on every commit that touches the skill, and two bumps for one feature would be noise - cost if wrong: one commit to split later (2026-12-24); inline "step -> verify" lists and plan-less task-log Steps are out of scope; base is `development`; this plan and PR #21 both touch `CHANGELOG.md` and `.grimoire/progress.md`, so whichever merges second resolves a small conflict.
**Open:** settled: `claude -p` is not signed in here, so T5 records the run steps instead of results.
**Out of scope:** listing skills from outside grimoire in `Read first`; changing SKILL.md routing; Antigravity install or rules (PR #20 covers them).
**Security:** none: skill text and an eval grader only; no auth, input, or integration path changes.
**Created:** 2026-12-24 13:55 (WIB)
**Updated:** 2026-12-24 14:10 (WIB)

## Tasks

### [x] T1. `plan` writes a Read first line per task

- Waits on: none
- Read first: none: skill text only, no code or UI change
- Files: skills/grimoire/references/plan.md (edit, step 4), skills/grimoire/references/plan-template.md (edit)
- Interface: task line `- Read first: <paths inside the grimoire skill folder>` or `- Read first: none: <reason>`. Selection rule in plan.md step 4, from SKILL.md routing: changes code -> `references/code-rules.md`; builds UI -> also `references/ui-design.md`, `references/ui-design-rules.md` (new screen or style: `references/ui-design-mockup.md`); fixes a failure of unknown cause -> `references/debug.md`; reviews a diff -> `references/code-rules-review-checklist.md` (UI diff: `references/ui-design-review.md`); writes DESIGN.md -> `references/ui-design-template.md`; code task while `.grimoire/learnings.md` exists -> `references/self-learn.md`. Template header line says the paths are inside the grimoire skill folder; template notes that `Loaded` is added only by plan-execute.
- Test: doc-only, the Verify command serves as the test.
- Edge cases: doc-only task: `none: <reason>`; older plan with no line: handled in T2.
- Size budget (AGENTS.md: existing files grow at most 10%): plan.md <= +650 B, plan-template.md <= +200 B.
- Verify: `scripts/check-skills.sh` -> all pass, plan.md under 8000 B; `grep -c "Read first" skills/grimoire/references/plan*.md` -> each file > 0
- Loaded: references/plan.md, references/plan-template.md, references/plan-execute.md (earlier); skills: none

### [x] T2. `plan-execute` reads them and records `Loaded` (revised: committed with T1)

- Waits on: T1
- Read first: none: skill text only, no code or UI change
- Files: skills/grimoire/references/plan-execute.md (edit)
- Interface: task loop gains a MUST step: before the task's first edit, read each `Read first` file not yet read in this session (new session: read again); no line (older plan): pick by the plan.md rule and say so. On `[x]` or `[!]`, add one line under the task: `- Loaded: <grimoire files read for this task, "(earlier)" for ones read before it this session>; skills: <other skills loaded, or none>`. List only files actually opened, never copy `Read first`; a listed file not read becomes `not read: <file>: <reason>`. Finish report names every task whose `Loaded` misses a `Read first` file.
- Test: doc-only, the Verify command serves as the test.
- Edge cases: task stopped before any edit: `Loaded` still written; resumed task: reads again because it is a new session.
- Size budget: plan-execute.md <= +375 B (10% of 3750 B); keep the selection rule in plan.md only and point to it.
- Verify: `scripts/check-skills.sh` -> all pass; `grep -n "Loaded" skills/grimoire/references/plan-execute.md` -> task loop and Finish lines
- Loaded: references/plan-execute.md, references/plan.md (earlier); skills: none

### [x] T3. Version, changelog, and guide (revised: version and CHANGELOG moved into T1 for the hook)

- Waits on: T2
- Read first: none: docs only
- Files: docs/skills/plan.md (short paragraph)
- Interface: CHANGELOG states the delta from `scripts/check-skills.sh` (estimate +1100 B, ~275 tokens, +1.6%) and the per-file growth.
- Test: doc-only, the Verify command serves as the test.
- Edge cases: none: text only.
- Verify: `scripts/check-skills.sh && make test-hooks` -> pass
- Loaded: none; skills: none

### [x] T4. Eval fixture `lifecycle-reads`

- Waits on: T2
- Read first: references/code-rules.md
- Files: evals/fixtures/lifecycle-reads/ (new: `workdir-from` lifecycle, same two prompts, `with-only`, rubric.md, grader.py), evals/README.md (table row)
- Interface: grader scores K1 every task in the saved plan has `Read first`, and tasks touching `ledger.py` or `cli.py` list `references/code-rules.md`; K2 the phase-2 transcript reads `code-rules.md` before its first edit of `ledger.py` or `cli.py` (main measure); K3 every `[x]` task has `Loaded`, and a phase-2 `Loaded` names `code-rules.md` only if the transcript shows that read (honesty).
- Test: `python3 evals/fixtures/lifecycle-reads/grader.py --self-check`: synthetic transcripts with read-before-edit, edit-before-read, no read, and a false `Loaded` each get the expected score.
- Edge cases: tool reads through `cat` or `sed` in Bash count as reads; transcript formats of claude, opencode, and agy.
- Verify: self-check command -> all cases match
- Loaded: references/code-rules.md; skills: none

### [!] T5. Run the eval and record the result

- Waits on: T3, T4
- Read first: none: runs and records results, no code change
- Files: evals/README.md, CHANGELOG.md (result lines)
- Interface: 3 runs with grimoire 0.20.0 (from `development`) vs 3 with 0.21.0, Claude Haiku, compare K2. If the CLI cannot run here, record "not run" and the commands for the user, including `evals/run.sh agy with 3`.
- Test: the runs themselves.
- Edge cases: Open item above.
- Verify: `python3 evals/grader/summary.py` on the run dirs -> K2 per version printed; result marked proven or NOT PROVEN
- Stopped: `claude -p` reported it is not signed in; recorded NOT PROVEN and the run steps in the fixture rubric.
- Loaded: references/plan-execute.md (earlier); skills: none

## Review focus

- Weak models copy `Read first` into `Loaded` without reading: covered by T4 K3.
- Token cost of re-reading per task: covered by T2 (once per session).
