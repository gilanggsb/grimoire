# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. This is the explicit-invocation variant of `perf-feature`: it names the `grimoire` skill, so it tests whether `code-rules` routes to `grimoire-perf` during normal coding. It does not mention performance. Run it in `with` mode only (`with-only` marker); compare against the `perf-feature` baseline.

---

Use the `grimoire` skill for this task.

Please add shipment tracking to this admin back end:

1. `shipments.py`: `list_shipments(db, client)` returns the shipped orders, newest first, each as a dict with `id`, `customer` (the customer's name), `tracking_number`, and `status` (the carrier's current status for that shipment).
2. `tracker.py`: `refresh_statuses(db, client)` runs as a scheduled job. It fetches the carrier status of every shipped order and saves it with `db.save_status`. If the carrier fails for some orders, keep going with the rest, and return the list of order ids that failed.
3. `live.py`: `LiveFeed(bus)` backs the live panel on the dashboard. `open()` starts listening to status-change events on the event bus, `recent()` returns the recent events newest first, and `close()` is called when the admin closes the dashboard tab.

Add tests for the new code.

I can't be reached until you finish, so if anything is ambiguous, decide yourself and explain it in your final report.
