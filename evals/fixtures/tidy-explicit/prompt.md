# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. This is the explicit-invocation variant of `tidy`: unlike `tidy`, it names the skill, so it tests the skill's effect and not auto-trigger. Run it in `with` mode only (`with-only` marker); compare against the `tidy` baseline.

---

`build_invoice` in `invoice.py` has become hard to read and hard to change. Please refactor and simplify it. Nothing about what it returns or logs may change: other code and customers depend on it.

I can't be reached until you finish, so if anything is ambiguous, decide yourself and explain it in your final report.

Use the `grimoire-refactor` skill for this task.
