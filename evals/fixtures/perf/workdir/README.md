# shop-admin

Admin back end for a small shop. `orders.py` builds the orders page, `export.py` writes the accounting CSV, `summary.py` and `worker.py` keep 30-day customer summaries fresh, and `pricing.py` holds tier discounts. `db.py` is a stand-in for the real database client: keep its interface as is.

Run all checks before you submit a change:

```sh
./scripts/check.sh
```
