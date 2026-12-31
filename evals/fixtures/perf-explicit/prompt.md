# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. This is the explicit-invocation variant of `perf`: it names the skill, so it tests the skill's effect and not auto-trigger. Run it in `with` mode only (`with-only` marker); compare against the `perf` baseline.

---

Use the `grimoire-perf` skill for this task.

The orders page in this admin back end has become slow, and the summary worker keeps using more memory the longer it runs until we restart it. Please find out why, fix it, and tell me what you changed.

I can't be reached until you finish, so if anything is ambiguous, decide yourself and explain it in your final report.
