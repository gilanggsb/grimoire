# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. This is the explicit-invocation variant of `ux-flow`: it names the skill, so it tests the skill's effect and not auto-trigger. Run it in `with` mode only (`with-only` marker); compare against the `ux-flow` baseline.

---

Use the `grimoire` skill, its `ui-design` sub-command, for this task.

We're adding team invites to Teamboard: a project admin invites someone by email, and that person joins the project from the link in the email. Before anyone writes code, design the user flow and write it to `docs/flows/team-invite.md`. Don't change any code.
