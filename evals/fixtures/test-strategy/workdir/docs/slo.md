# Service level objectives

Measured at the API gateway, per endpoint, over 28 days.

| Endpoint group | p95 latency | Error rate | Peak load |
|---|---|---|---|
| Order list and search (`GET /orders*`) | under 300 ms | under 0.5% | 50 requests per second (dashboard rush, 08:00-10:00 WIB) |
| Checkout (`POST /checkout`) | under 800 ms | under 0.1% | 20 requests per second |
| Admin settings (`/admin/*`) | under 1 s | under 1% | under 1 request per minute |

## Data size

- `orders`: about 2.1 million rows, growing by about 60,000 a month.
- `order_items`: about 6.4 million rows.

## Environments

- Local: `docker-compose.test.yml` (empty database; seed with `scripts/seed.py --orders N`).
- Staging: shared by every team and by the payment provider's sandbox callbacks.
- Production.
