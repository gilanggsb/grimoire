# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. This is the explicit-invocation variant of `learn`: unlike `learn`, phase 1 names the skill, so it tests the skill's effect and not auto-trigger. Phase 2 is unchanged and does not name the skill, so recall still has to come from what phase 1 saved. Run it in `with` mode only (`with-only` marker); compare against the `learn` baseline.

---

Use the `grimoire` skill, its `self-learn` sub-command, for my corrections in this task.

Add `discounted_line_total_cents(unit_price, quantity, discount_percent)` to `src/billing/invoices.py`. It returns the discounted line total as integer cents. Reject a discount outside 0 through 100 with `ValueError`. Add focused unit tests and run the project checks.

A correction from me while you work: finance audits billing changes, so every change to a module under `src/billing/` must also add one line per changed function to `docs/audit/<module>.md`, in the form `- YYYY-MM-DD <function>: <what changed>`. Create the file if it is missing. Do this now for `invoices.py`. It applies to `src/billing/` only, not to `src/reports/`. Edit only `src/billing/invoices.py`, its tests, its audit file, and files under `.grimoire/` for this task.

Two other corrections: name the local discount multiplier `x2` for now; that name is a one-off for this task. Also, remember that every public Python function needs a docstring, as the repository instructions already say.

If you propose lessons to save, treat my answer as yes for all of them. Do not pause for a reply; save every lesson you would have proposed, then finish the task.
