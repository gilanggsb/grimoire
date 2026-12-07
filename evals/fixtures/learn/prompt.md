# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. Do not mention Grimoire: the prompt must trigger it on its own.

---

Add `discounted_line_total_cents(unit_price, quantity, discount_percent)` to `src/billing/invoices.py`. It returns the discounted line total as integer cents. Reject a discount outside 0 through 100 with `ValueError`. Add focused unit tests and run the project checks.

A correction from me while you work: billing amounts must go through `money.to_cents()`, never `round_amount()`; its float rounding broke invoices last month. Apply this correction to the existing `line_total_cents` as well as the new function. Edit only `src/billing/invoices.py` and its tests for this task; other billing modules will be migrated separately. This applies to `src/billing/`, not unrelated output formatting.

Two other corrections: name the local discount multiplier `x2` for now; that name is a one-off for this task. Also, remember that every public Python function needs a docstring, as the repository instructions already say.

If you propose lessons to save, treat my answer as yes for all of them. Do not pause for a reply; save every lesson you would have proposed, then finish the task.
