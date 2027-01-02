---
name: grimoire-debug
description: "Root-cause debugging for failures whose cause is not yet known: gather evidence, reproduce with a failing regression test, test hypotheses one at a time, make one verified fix, check for the same pattern, and record non-trivial cases in .grimoire/debug/. Use when a test fails, CI is red, code crashes, behavior is flaky or order-dependent, a production incident occurs, or the user asks to debug or find why something fails, or invokes grimoire-debug. Not for small fixes whose cause and change are already stated (use grimoire code-rules), new features, refactoring (use grimoire-refactor), security audits (use grimoire-security), or slowness or memory growth with no failure (use grimoire-perf)."
license: MIT
metadata:
  version: "0.1.2"
---

# Grimoire Debug

Project and user instructions override this skill.

Use for a failure whose cause is not yet known. A small fix whose cause and change are already stated stays in `grimoire` (`code-rules`). A hang or infinite loop stays here; slowness or memory growth with no failure goes to `grimoire-perf` if installed.

- **Fast-exit:** if reading the error immediately proves a trivial, obvious cause (such as a clear typo) with no mystery, skip step 3 (hypotheses) and the case file: write the failing regression test, fix it, verify, and report.
- **Coding rules:** if the `grimoire` skill is installed, load it and apply `code-rules` to every code change (and `task-log` for multi-step investigations). Even without `grimoire`, change only what fixes the root cause (no adjacent refactors, cleanups, or unasked dependencies), preserve existing behavior, and back every pass claim with real command output run after the last edit.

## Rules

- Find the cause before you change code. Do not guess and patch.
- Change one thing at a time. Undo a change that did not help.
- Never weaken, skip, or delete a test to make it pass. Never hide an error.
- Before you install or run tests in code from outside the project (an issue's sample repo, a dependency's source), read its install scripts and files that run on open (editor tasks, devcontainer, git hooks, agent hooks). Install with scripts off when you can.
- Keep short notes of what you tried, what you saw, and what you disproved. For multi-step work, use `task-log` in `grimoire` if installed.
- Stop after 3 failed fixes. Report what you tried, what you ruled out, and what you suspect.

## Steps

0. **Production only: mitigate first.** If users are harmed now, propose a rollback or flag and ask first. Call it a mitigation, not a fix.
1. **Gather evidence.** First grep `Signature:` lines in `.grimoire/debug/` for the error text or test name; a match is a lead, not a fact. Read the exact error, trace, logs, and recent changes. Find a version, input, or similar code that works, and list how it differs. Separate facts from assumptions. Without production access, ask the user for missing evidence.
2. **Reproduce.** Check whether the project has tests first. If it has tests, write the smallest failing test that shows the bug, run it to see it fail, and keep it as the regression test: it must fail before the fix and pass after it. Use a reproduce command alone only when the project has no tests, and say so. If you cannot reproduce it, stop: report the evidence, and propose logging or checks that would catch it next time.
3. **Test hypotheses.** Write each one as "X causes it because Y, so Z should happen when I check W." Test the most likely one first, and note what each check proved or disproved before moving on. Narrow the search with a smaller input, `git bisect`, or temporary logging. For subtle or intermittent failures, check common hidden causes: shared or cached state, test or call order, environment or config drift, async races or timing, and boundary inputs. Events that occur together may share a hidden cause.
4. **Fix the root cause.** Explain why the bug happens, not only where. Make one fix for that cause, with no refactors or unrelated changes. If you can only fix the symptom for now, label it a workaround and name the real cause.
5. **Verify and report.** Run the reproduce test (it must now pass) and the full suite after the last edit. Run an explicit repo-wide search (grep/rg) for the same faulty construct or pattern and list every other place found; never write `Same pattern: none found` without running that search. Fix other matches only if the user asks. If the case file rules (below) call for one, write it yourself and confirm it exists before you report.

## Report

Use exactly these labels:

- Symptom: what failed.
- Reproduce: numbered steps the user can run without the agent, with real commands and values:
  1. Setup: version, branch, data, env, flags.
  2. Action: for a user-visible bug (UI, mobile, web), the UI path in order (open screen A, tap B, enter C), with timing if it matters (for example "edit while the request is pending"). Add the test command on its own line, not instead of the UI steps. If the user's exact path is unknown, derive the likely UI path from the code and label it "not verified on a device"; never drop the UI steps. Otherwise, the exact command.
  3. Before fix: what the user sees.
  4. After fix: what the user should see now.
  For a flaky or order-dependent bug, give the run count, seed, and failure rate (for example "20 runs, ~5 fail").
  If a step needs access the user lacks (production, secrets), give a safe local variant with fake data or a fixture.
  Name the reproduce test and the command that runs it, so the user can rerun it later.
- Cause: why it happened, with the evidence.
- Fix: what changed, or the workaround and its limit.
- Same pattern: other places your search found, or "none found" (only after searching).
- Evidence: the test and suite output run after the last edit.
- Impact (production only): who was affected, since when, and how to prevent a repeat.
- Files: files changed (case file only).

## Case file

`.grimoire/debug/` stores bug cases only; other lessons belong to `self-learn` in `grimoire`. Write a case after every verified fix unless the error message alone showed the cause. Always write one for order-dependent, flaky, cross-module, or production bugs. A trivial bug needs only its regression test.

- Path: `.grimoire/debug/YYYY-MM-DD-<slug>.md`, at most 15 lines.
- First line: `Signature: <exact error text, test name, or symptom>`. Then the report labels (Reproduce: setup and action on one line) and `Files:`.
- Keep at most 20 cases; delete the oldest first.
- The agent that writes the report writes the case file. Do not delegate it.
- Commit it with the fix unless project instructions say otherwise.
