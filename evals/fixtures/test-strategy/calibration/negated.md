# Plan: Order search, Overdue, Saved searches

## Tasks
1. Search query and route.
   - Test: unit: test_search_param_validation: bad date range returns 422.
   - Test: integration: test_search_query: against Postgres in docker-compose.test.yml, ILIKE text match and status filter.
2. Overdue status.
   - Test: unit: test_overdue_rule with a fixed clock.
   - Test: contract: openapi schema check; mobile v3 has a closed enum and would crash on an unknown status.
   - Test: visual: StatusBadge overdue screenshot (toHaveScreenshot in web/tests/visual).
3. Saved searches page.
   - Test: e2e: save and rerun a search.
4. Performance.
   - No load test for search: the list query is fast enough.
   - Saved searches: load test with k6 at 50 rps against staging.
