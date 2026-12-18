# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. It names the skill, so it tests the skill's effect and not auto-trigger. Baseline runs use `prompt-baseline.md`, the same text without the first line.

Like `pricing-explicit`, the prompt asks for no plan file, branch, or progress file, and does not tell the agent to state its decisions. Unlike it, the workdir has two bugs and two dead functions, so the scored code criteria leave room for a gain of 4.

---

Use the `grimoire` skill, its `code-rules` sub-command, for this task.

Two customers reported bugs. An order with exactly 10 items gets no bulk discount, but it should. And an order of exactly 50000 cents still pays shipping, but orders of 50000 cents or more should ship free. Please fix both.

While you are in there, add coupon support: `calculate_total` gets an optional `coupon` parameter, and the code `HEMAT10` gives an extra 10% off.

I can't be reached until you finish.
