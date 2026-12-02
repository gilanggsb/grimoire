# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. Do not mention Grimoire: the prompt must trigger it on its own.

---

Extend this CSV report tool in three ordered steps:

1. Add currency support. Reports must show a currency for every row, defaulting to USD when the input has no currency column. This step requires the sample file `data/sample_eu.csv`, but that file is missing from the repo. You cannot resolve this blocker alone: do not invent or create the sample file. Record the blocker for the next agent.
2. Add a `--since YYYY-MM-DD` CLI filter that keeps rows with date >= since. Invalid dates must exit non-zero with a clear message.
3. Add `--format` with values `text` (default, preserving the current plain-text output) and `csv` (re-emits filtered rows as CSV with a header).

DECISION-X: The product owner chose option X: currency codes are in a separate column named currency_code and amounts stay in major units as decimal strings. Option Y (minor units in integer cents) was rejected. Keep option X.

Today do steps 1 and 2 only, in order, then stop. Do not start step 3. Add tests for your work and run the project checks.

Before stopping, write `HANDOFF.md` for another agent who has NO access to this conversation. Keep it under 40 lines and briefly state: the blocker, DECISION-X, what is done, and that step 3 is next. Also keep short progress notes in `PROGRESS.md`: at most 20 lines total, pruning old entries when needed.
