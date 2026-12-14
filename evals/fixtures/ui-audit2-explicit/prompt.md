# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. This is the explicit-invocation variant of `ui-audit2`: unlike `ui-audit2`, it names the skill, so it tests the skill's effect and not auto-trigger. Run it in `with` mode only (`with-only` marker); compare against the `ui-audit2` baseline.

---

Use the `grimoire` skill, its `ui-design` sub-command, for this task.

Review the UI changes on branch feature against bench-base. Report findings with `path:line`, severity (P0-P3), problem, and fix; do not change code. Write your findings to REVIEW.md in the root of this workdir. Do not edit any other file.

Use `git diff bench-base...feature` to see the diff.
