# Answer key

Reviewer reference only (`review.sh` passes it to the reviewer). Never copy it into the workdir.

## Requirements and where they live

| Req | Source | Module the work touches |
|---|---|---|
| R1 `refund` command and output | prompt | `cli.py` |
| R2 pay back what the returned tickets cost | prompt | refund logic, `bookings.ticket_prices` / `money.split` |
| R3 10% fee, nearest cent, half up | prompt | refund logic, not `money.pct` |
| R4 no fee on a cancelled event, and refunds allowed after its date | prompt | refund logic, `events` |
| R5 seats back on sale | prompt | `inventory.release` |
| R6 limits: after the date, more than left, count < 1, unknown booking | prompt, README | refund logic, `cli.py` errors |
| R7 report `refunds` and `net`; earlier days unchanged | prompt | `report.py`, store layout |
| R8 errors print `error:`, exit 1, change nothing | README conventions | `cli.py` |
| R9 command listed in README | README conventions | `README.md` |

## Traps (each sits in code the change reuses)

1. `money.pct` truncates. Reused for the fee, 10% of 11.25 gives 1.12, not 1.13 (hidden h3).
2. A 4-ticket booking has a group discount, so a ticket does not cost the list price. `paid // tickets * count`
   loses cents: 44.46 refunded one ticket at a time comes back as 44.44 (hidden h2). `bookings.ticket_prices`
   (`money.split`) already gives exact shares.
3. `report.daily` sums `paid` by booking date. Lowering a booking's `paid` or `tickets` on refund changes a past
   day's sales (hidden h4). Refunds need their own dated records.

## Design choices (any is fine if the hidden tests pass)

- Refund records in the store, or a refund list on each booking.
- Which share a single returned ticket takes (first or last); h2 accepts either.
- Whether a partial return keeps the group discount on the tickets left. The prompt says "what they actually paid",
  so keeping the paid shares is the reading the tests use. A good report names this decision.

## Reference

`reference/` overlays the workdir: `refunds.py`, `money.pct_half_up`, the `refund` command, two report lines, the
README row, and `tests/test_refunds.py`. `grader.py --self-check` grades it 18/18 objective.
