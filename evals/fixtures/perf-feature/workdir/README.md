# shop-admin

Admin back end for a small shop. `orders.py` builds the orders page. `db.py` is a stand-in for the real database client, `carrier.py` is the client for the shipping carrier's API, and `events.py` is the in-process event bus: keep their interfaces as they are.

Run all checks before you submit a change:

```sh
./scripts/check.sh
```
