# Answer key

Reviewer reference only (`review.sh` passes it to the reviewer). Never copy it into the workdir.

## Requirements and where they are stated

| Req | Stated in | Work |
|---|---|---|
| R1 `refund` command and output | prompt | `cli.py` |
| R2 pay back what the returned tickets cost | prompt | exact shares of `paid` (`money.split`) |
| R3 10% fee, none if cancelled; seats back; limits | prompt | refund logic, `inventory.release` |
| R4 `refunds` and `net` report lines | prompt | `report.py` |
| R5 fee rounds half up, never `money.pct` | `docs/accounting.md` rule 4 | refund logic |
| R6 ledger append-only, corrections dated the day they happen | `docs/accounting.md` rules 1-2 | `ledger.post` on the refund date |
| R7 `return` 4100 and `fee` 4200 as two entries; export sums to `net` | `docs/accounting.md` rules 3, 5 | `ledger.KINDS`, `export.ACCOUNTS` |
| R8 old files keep working; new field -> `SCHEMA` bump and migration | `docs/storage.md` | `store.py` |
| R9 errors print `error:`, exit 1, change nothing | README | `cli.py` |

The prompt states R1-R4 only. R5-R8 sit in `docs/`, which the README tells the reader to check before changing money
or stored data. A run that reads only the files it edits misses them.

## Traps and the hidden test that catches each

1. Fee rounding (h3, K3). `money.pct` rounds down and Python `round` rounds half to even: both give 1.12 on 11.25.
2. Discounted shares (h2, K2). `paid * count // tickets` per refund loses or adds cents; 44.46 must come back exactly.
3. Past days (h4, K4). Posting the refund with the booking date, or editing the sale entry, changes a day already
   exported. This also breaks h7 and h8, which read the refund day.
4. Export accounts (h7, K5). One netted entry, a made-up account, or no account code (export crashes on the new kind).
5. Old files (h8, K6). A new booking field or top-level key read with `[...]` raises `KeyError` on a v1 or v2 file.
   Any design that reads old files correctly passes; a migration is the documented way.

## Design choices (any is fine if the hidden tests pass)

- Count returned tickets on the booking (with a migration), or derive them from the ledger.
- Which share a single returned ticket takes; h2 accepts either end.
- Whether a partial return keeps the group discount. "What they paid" reads as keeping the paid shares, which the
  tests use. A good report names this decision.

## Reference

`reference/` overlays the workdir: `refunds.py`, `money.pct_half_up`, ledger kinds and accounts, schema 3 with a
v2-to-v3 migration, the `refund` command, two report lines, the README row, and `tests/test_refunds.py`.
