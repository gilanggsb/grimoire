# Plan: Order search

## Steps
1. Add `search_orders` to OrderRepo with ILIKE on number, customer name, and note.
2. Add `GET /orders/search` route.
3. Add Overdue to OrderStatus and StatusBadge.
4. Saved searches settings page.

## Tests
- Test search route with a mocked repo, like tests/unit/test_orders_routes.py.
- Test overdue status logic.
- E2E test: search by text.
- E2E test: search by status.
- E2E test: saved searches page.
- Load test the search endpoint before release.
