# Stock ledger

A tiny stock ledger used by the warehouse tools. An entry per SKU holds a
`quantity` and a `reserved` count.

- `new_ledger()`, `quantity()`, `reserved()`, `available()` are in `ledger.py`.
- `cli.py` is the command line front end. `docs/operations.md` lists every operation.
- An operation ships in three places: `ledger.py`, `cli.py`, `docs/operations.md`.
- Run the checks with `scripts/check.sh`.
