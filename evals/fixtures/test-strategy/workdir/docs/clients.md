# API clients

| Client | Repository | Release | Share of order API calls |
|---|---|---|---|
| Web dashboard | this repository (`web/`) | deploys with the API | 55% |
| Kedai Mobile v4 | kedai-mobile | app stores | 27% |
| Kedai Mobile v3 | kedai-mobile (v3 branch) | app stores, no longer updated | 18% |

About 40% of active mobile users are still on v3.

## Known client behavior

- Mobile v3 parses `Order.status` into a closed enum (`pending`, `paid`, `shipped`, `cancelled`). An unknown value throws while the order list renders, and the screen shows an error instead of the list.
- Mobile v4 maps any unknown `status` to "Other".
- Both mobile versions read `GET /orders` responses through the schema in `openapi.yaml`.
