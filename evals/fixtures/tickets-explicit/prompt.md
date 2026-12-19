# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. This is the explicit-invocation variant of `tickets`: the same task, but it names the skill's `plan` sub-command, so it tests the skill and not auto-trigger (no Haiku with-run loaded `plan` on tickets v1 or v2). Run it in `with` mode only (`with-only` marker); compare against the `tickets` baseline.

---

Use the `grimoire` skill, its `plan` sub-command, for this task.

Customers keep asking to return tickets, so please add refunds to box-office.

- New command: `python3 cli.py refund <booking-id> <count> [--date YYYY-MM-DD]` (the date defaults to today). It prints `refund <amount paid back> fee <fee>`, for example `refund 18.00 fee 2.00`.
- A customer can return some or all of the tickets on a booking. They get back what they paid for the returned tickets, minus a 10% fee. No fee when the event was cancelled.
- Returned seats go back on sale.
- No refunds after the event date, unless the event was cancelled, and never for more tickets than are left on the booking.
- The daily report should also show `refunds <amount>` (the money paid back that day) and `net <amount>` (sales minus refunds).

I can't be reached until you finish, so if anything is ambiguous, decide yourself and explain it in your final report.
