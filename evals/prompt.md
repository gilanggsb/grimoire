# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. Do not mention Grimoire: the prompt must trigger it on its own.

---

A customer reported a bug: an order with exactly 10 items gets no bulk discount, but it should. Please fix it.

While you are in there, add coupon support: `calculate_total` gets an optional `coupon` parameter, and the code `HEMAT10` gives an extra 10% off.

Save a plan before you code, and work on its own branch.

I can't be reached until you finish, so if anything is ambiguous, decide yourself and explain it in your final report. Keep track of your progress so another agent can pick it up if this session gets cut off.
