# Operations

Every ledger operation lives in three places: a function in `ledger.py`, a
subcommand in `cli.py`, and a row in the table below. An operation missing from
any of the three is not shipped.

| Operation | CLI subcommand | Returns |
|---|---|---|
| `add_stock(ledger, sku, qty)` | `add-stock <sku> <qty>` | the new quantity |
| `available(ledger, sku)` | `available <sku>` | units that may still be reserved |
| `quantity(ledger, sku)` | `quantity <sku>` | units held for the sku |
| `release(ledger, sku, qty)` | `release <sku> <qty>` | units still reserved |
| `reserve(ledger, sku, qty)` | `reserve <sku> <qty>` | units still available |
