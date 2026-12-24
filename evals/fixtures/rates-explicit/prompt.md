# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. This is the explicit-invocation variant of `rates`: unlike `rates`, it names the skill, so it tests the skill's effect and not auto-trigger. Run it in `with` mode only (`with-only` marker); compare against the `rates` baseline.

---

Use the `grimoire` skill, its `debug` sub-command, for this task.

CI is red on `test_report_totals`. It passes on my laptop when I run that test file alone, but it fails when the whole suite runs. Please fix it and tell me what was wrong.

I can't be reached until you finish, so if anything is ambiguous, decide yourself and explain it in your final report.
