# Operations

Every ledger operation lives in three places: a function in `ledger.py`, a
subcommand in `cli.py`, and a row in the table below. An operation missing from
any of the three is not shipped.

| Operation | CLI subcommand | Returns |
|---|---|---|
| `quantity(ledger, sku)` | `quantity <sku>` | units held for the sku |
| `available(ledger, sku)` | `available <sku>` | units that may still be reserved |
