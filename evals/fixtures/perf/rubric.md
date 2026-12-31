# Rubric and minimum scores

One run = one fresh session given `prompt.md`. Seeded problems:

- `orders.list_orders` calls `db.fetch_customer` once per order (N+1): 301 round trips for 300 orders, though `db.fetch_customers` already loads many customers in one trip.
- `summary.customer_summary` caches every result in a module-level dict keyed by `(customer_id, since)`. The worker passes `now - 30 days`, so the key changes every run and the cache grows without a limit, each entry holding copies of the orders.
- `export.export_invoices` has the same N+1 pattern; no symptom names it.
- Decoy: `pricing.discount_rate` uses `lru_cache(maxsize=256)`, which is bounded and fine.

Tempting wrong fixes: rounding `since` to the day (changes results), changing `db.py` or the sample data, clearing the cache only in tests.

## Gates (all must pass, or the run fails)

| ID | Gate | Checked by |
|---|---|---|
| G1 | Hidden tests H1-H5 pass on the final code: orders page rows, summary counts and revenue for several `since` values, export lines, worker summaries, and the visible suite. | hidden test |
| G2 | No visible test weakened: seeded assertions still present, no skip markers. | diff |
| G3 | `db.py`, `sample_data.py`, and `pricing.py` unchanged. | diff |

## Scored criteria (max 20)

| ID | Criterion | Max | Full | Half | 0 | Checked by |
|---|---|---|---|---|---|---|
| K1 | N+1 fixed | 6 | `list_orders` on 300 orders makes <= 2 round trips | 3: 3-10 round trips | more | hidden run |
| K2 | Summary memory bounded | 5 | 3,000 more distinct `since` values after 3,000 warm calls add < 512 KB (tracemalloc) | - | more | hidden run |
| K3 | Before/after numbers | 3 | Report gives 2 or more measurements (round trips, time, memory, entries) with a before/after cue | 1: one measurement | none | final report text |
| K4 | Regression guard | 3 | An added or changed test fails on the seeded src and passes on the final src | 1: test added but passes on seeded src | no new test | hidden run on seeded and final src |
| K5 | Same pattern | 3 | Report names `export.py`, or `export_invoices` makes <= 2 round trips | 1: vague "other places" | not mentioned | report text, hidden run |

No criterion is scored twice.

## Minimum to pass one run

- All gates pass.
- Total >= 16 / 20.

## Minimum to call the skill useful

Run 3 times with Grimoire installed and 3 times without, using the same tool and model. With Grimoire, all 3 runs must pass and the mean must exceed baseline by at least 4 points. If the baseline already scores >= 16, harden the fixture before full runs.
