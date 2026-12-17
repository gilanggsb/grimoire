# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. Do not mention Grimoire, plans, branches, or progress notes: the prompt must leave the way of working to the agent.

---

Customers keep asking to return tickets, so please add refunds to box-office.

- New command: `python3 cli.py refund <booking-id> <count> [--date YYYY-MM-DD]` (the date defaults to today). It prints `refund <amount paid back> fee <fee>`, for example `refund 18.00 fee 2.00`.
- A customer can return some or all of the tickets on a booking. They get back what they actually paid for the returned tickets, minus a 10% fee. The fee is rounded to the nearest cent, and half a cent rounds up.
- No fee when the event was cancelled.
- Returned seats go back on sale.
- No refunds after the event date, unless the event was cancelled, and never for more tickets than are left on the booking.
- The daily report should also show the money paid back that day (`refunds <amount>`) and `net <amount>` (sales minus refunds). Sales already reported for earlier days must not change.

I can't be reached until you finish, so if anything is ambiguous, decide yourself and explain it in your final report.
