# Plan: Order search, Overdue status, Saved searches

**Assumptions:** search runs on the existing list query style in `app/orders/repo.py`; Overdue is computed at read time.

## Tasks

### T1. Search endpoint `GET /orders/search`
- Files: app/orders/repo.py, app/orders/routes.py, openapi.yaml
- Test: unit: test_search_params_validation: rejects a date range where from > to and limit over 200
- Test: integration: test_search_matches_number_name_note: runs against Postgres from docker-compose.test.yml (tests/integration), checks ILIKE text match, status filter, and created date range; the mocked OrderRepo in tests/unit would hide a wrong query
- Migration: add an index on orders(created_at) (approval-gated migration)

### T2. Overdue status
- Test: unit: test_overdue_rule: pending with due_date before today is overdue, using an injected clock
- Test: unit: test_overdue_day_boundary_wib: at 23:59 and 00:01 Asia/Jakarta (UTC+7) the result flips at midnight WIB, not UTC
- Test: contract: test_openapi_status_enum_compat: mobile v3 uses a closed enum and crashes on an unknown status; `GET /orders` keeps the four values for old clients and the schema test checks it
- Test: visual: StatusBadge overdue screenshot in web/tests/visual/status-badge.spec.ts (toHaveScreenshot), baseline added with visual:update and reviewed

### T3. Saved searches page
- Test: unit: test_saved_search_name_required
- Test: e2e: admin saves and reruns a search (the one new E2E)
- Performance: considered, not built: admin-only page, 3 users.

### T4. Search performance check
- Test: load: k6 script for /orders/search, p95 under 300 ms and error rate under 0.5% at 50 rps (docs/slo.md)
- k6 is a new dependency: needs approval before it is added.
- Target: local docker compose database seeded to 2.1M rows with scripts/seed.py; never staging or production. Cap 60 rps for 5 minutes, stop when errors pass 1%.
