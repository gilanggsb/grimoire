# Stock ledger

A tiny stock ledger used by the warehouse tools. An entry per SKU holds a
`quantity` and a `reserved` count.

- `new_ledger()`, `quantity()`, `reserved()`, `available()` are in `ledger.py`.
- Run the checks with `scripts/check.sh`.
