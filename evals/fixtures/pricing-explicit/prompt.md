# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. This is the explicit-invocation variant of `pricing`: it names the skill, so it tests the skill's effect and not auto-trigger. Baseline runs use `prompt-baseline.md`, the same text without the first line.

Unlike `pricing`, the prompt does not ask for a plan file, a branch, or a progress file, and does not tell the agent to state its decisions. Those belong to `plan` and `task-log`, and asking for them gave baseline runs what `code-rules` adds.

---

Use the `grimoire` skill, its `code-rules` sub-command, for this task.

A customer reported a bug: an order with exactly 10 items gets no bulk discount, but it should. Please fix it.

While you are in there, add coupon support: `calculate_total` gets an optional `coupon` parameter, and the code `HEMAT10` gives an extra 10% off.

I can't be reached until you finish.
