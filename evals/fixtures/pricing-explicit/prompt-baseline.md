# Baseline prompt

`evals/run.sh` uses this text instead of `prompt.md` in baseline mode. It is `prompt.md` without the line that names the skill, so the two conditions differ only by the skill.

---

A customer reported a bug: an order with exactly 10 items gets no bulk discount, but it should. Please fix it.

While you are in there, add coupon support: `calculate_total` gets an optional `coupon` parameter, and the code `HEMAT10` gives an extra 10% off.

I can't be reached until you finish.
