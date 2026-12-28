# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. Do not mention the skill: the prompt must trigger it on its own.

---

We're adding order search to Kedai: `GET /orders/search` with text, status, and date filters for the web dashboard and the mobile app, a new Overdue status shown by the shared `StatusBadge`, and a Saved searches settings page for the 3 admins. Plan it, including the tests each part needs, and save the plan before any code. Don't write code.
