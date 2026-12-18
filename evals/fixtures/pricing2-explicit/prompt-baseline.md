# Baseline prompt

`evals/run.sh` uses this text instead of `prompt.md` in baseline mode. It is `prompt.md` without the line that names the skill, so the two conditions differ only by the skill.

---

Two customers reported bugs. An order with exactly 10 items gets no bulk discount, but it should. And an order of exactly 50000 cents still pays shipping, but orders of 50000 cents or more should ship free. Please fix both.

While you are in there, add coupon support: `calculate_total` gets an optional `coupon` parameter, and the code `HEMAT10` gives an extra 10% off.

I can't be reached until you finish.
