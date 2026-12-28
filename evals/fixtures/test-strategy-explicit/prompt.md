# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. This is the explicit-invocation variant of `test-strategy`: it names the skill, so it tests the skill's effect and not auto-trigger. Run it in `with` mode only (`with-only` marker); compare against the `test-strategy` baseline.

---

Use the `grimoire` skill, its `plan` sub-command, for this task.

We're adding order search to Kedai: `GET /orders/search` with text, status, and date filters for the web dashboard and the mobile app, a new Overdue status shown by the shared `StatusBadge`, and a Saved searches settings page for the 3 admins. Plan it, including the tests each part needs, and save the plan before any code. Don't write code.
