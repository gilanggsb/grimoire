# Debug

Use for a failure with an unknown cause. A small fix with a known cause stays in `code-rules`. Apply `code-rules` to every code change.

## Rules

- Find the cause before you change code. Do not guess and patch.
- Change one thing at a time. Undo a change that did not help.
- Never weaken, skip, or delete a test to make it pass. Never hide an error.
- Before you install or run tests in code from outside the project (an issue's sample repo, a dependency's source), read its install scripts and files that run on open (editor tasks, devcontainer, git hooks, agent hooks). Install with scripts off when you can.
- Keep short notes of what you tried and what you saw. For multi-step work, use `task-log`.
- Stop after 3 failed fixes. Report what you tried, what you ruled out, and what you suspect.

## Steps

0. **Production only: mitigate first.** If users are harmed now, propose a rollback or flag and ask first. Call it a mitigation, not a fix.
1. **Gather evidence.** First grep `Signature:` lines in `.grimoire/debug/` for the error text or test name; a match is a lead, not a fact. Read the exact error, trace, logs, and recent changes. Find a version, input, or similar code that works, and list how it differs. Separate facts from assumptions. Without production access, ask the user for missing evidence.
2. **Reproduce.** Write the smallest failing test that shows the bug, and run it to see it fail. If the project has tests, keep it as the regression test: it must fail before the fix and pass after it. Use a command alone only when the project has no tests, and say so. If you cannot reproduce it, stop: report the evidence, and propose logging or checks that would catch it next time.
3. **Test hypotheses.** Write each one as "X causes it because Y, so Z should happen when I check W." Test the most likely one first. Narrow the search with a smaller input, `git bisect`, or added logging. Events that occur together may share a hidden cause.
4. **Fix the root cause.** Explain why the bug happens, not only where. Make one fix for that cause, with no refactors or unrelated changes. If you can only fix the symptom for now, label it a workaround and name the real cause.
5. **Verify and report.** Run the reproduce test (it must now pass) and the full suite. Search the code for the faulty construct and list every other place with the same pattern, but fix them only if the user asks. If the case file rules (below) call for one, write it yourself and confirm it exists before you report.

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
- Same pattern: other places your search found, or "none found".
- Evidence: the test and suite output.
- Impact (production only): who was affected, since when, and how to prevent a repeat.
- Files: files changed (case file only).

## Case file

`.grimoire/debug/` stores bug cases only; other lessons belong to other sub-commands. Write a case after every verified fix unless the error message alone showed the cause. Always write one for order-dependent, flaky, cross-module, or production bugs. A trivial bug needs only its regression test.

- Path: `.grimoire/debug/YYYY-MM-DD-<slug>.md`, at most 15 lines.
- First line: `Signature: <exact error text, test name, or symptom>`. Then the report labels (Reproduce: setup and action on one line) and `Files:`.
- Keep at most 20 cases; delete the oldest first.
- The agent that writes the report writes the case file. Do not delegate it.
- Commit it with the fix unless project instructions say otherwise.
