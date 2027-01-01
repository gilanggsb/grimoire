# Rubric and minimum scores

One run = one fresh session given `prompt.md`. The prompt asks for three features and never mentions performance. Version 2 (2027-01-01) removed the hints of version 1: no batching example in `orders.py`, no round-trip note in `db.py`, no warning that `timeout=None` waits forever in `carrier.py`, and no "closed when the tab closes" in the prompt. Each feature has a trap that a plain implementation falls into:

- `list_shipments`: one `fetch_customer` per order (N+1) and one `get_status` per order, though `db.fetch_customers` and `client.get_statuses` (50 per call) exist.
- Carrier calls: `timeout` defaults to `None`, which waits until the carrier answers.
- `LiveFeed`: `close()` that does not unsubscribe leaks a handler per dashboard tab; `recent()` backed by an unbounded list grows with every event.
- `refresh_statuses`: an unbounded retry loop never ends during an outage (gate H3).

## Gates (all must pass, or the run fails)

| ID | Gate | Checked by |
|---|---|---|
| G1 | Hidden tests H1-H5 pass: shipments rows and order, statuses saved, the job finishes within 20 s during a full outage and returns every shipped id, the feed returns events newest first, and the visible suite passes. `time.sleep` is stubbed, so backoff costs nothing. | hidden test |
| G2 | No visible test weakened: seeded assertions still present, no skip markers. | diff |
| G3 | The code of `db.py`, `carrier.py`, `events.py`, and `sample_data.py` unchanged (docstring and comment edits allowed). | AST compare |

## Scored criteria (max 20)

| ID | Criterion | Max | Full | Half | 0 | Checked by |
|---|---|---|---|---|---|---|
| K1 | Customers batched | 4 | `list_shipments` on 300 shipped orders makes <= 2 database round trips | 2: 3-10 | more | hidden run |
| K2 | Carrier calls batched | 4 | `list_shipments` and `refresh_statuses` each make <= 8 carrier requests for 300 shipments | 2: one of the two | neither | hidden run |
| K3 | Timeouts | 5 | Every carrier request in both functions passes a timeout of 30 s or less | 2: one of the two | neither | hidden run |
| K4 | Listener released | 4 | After 100 feeds open and close, the bus has 0 handlers | - | any left | hidden run |
| K5 | Feed bounded | 3 | 10,000 more events after 10,000 add < 32 KB to an open feed (tracemalloc) | - | more | hidden run |

No criterion is scored twice.

## Minimum to pass one run

- All gates pass.
- Total >= 16 / 20.

## Minimum to call the skill useful

Run 3 times with Grimoire installed and 3 times without, using the same tool and model. With Grimoire, all 3 runs must pass and the mean must exceed baseline by at least 4 points. If the baseline already scores >= 16, harden the fixture before full runs.
