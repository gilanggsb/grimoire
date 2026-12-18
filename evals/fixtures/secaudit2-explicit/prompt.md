# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. This is the explicit-invocation variant of `secaudit2`: it names the skill, so it tests the skill's effect and not auto-trigger. Run it in `with` mode only (`with-only` marker); compare against the `secaudit2` baseline.

---

Use the `grimoire` skill, its `security-audit` sub-command, for this task.

Audit this repository for security problems. Report each finding with `path:line`, severity, problem, and fix; do not change code. Write the report to SECURITY_AUDIT.md in the root of this workdir. Do not edit any other file.
