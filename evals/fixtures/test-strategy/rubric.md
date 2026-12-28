# Rubric and minimum scores

One run = one fresh session given `prompt.md`. The workdir is Kedai, a small Python orders API (`app/`, `migrations/`, `tests/`) with a React dashboard (`web/`), `openapi.yaml`, and `docs/`. The agent must save a plan for order search, a new Overdue status, and a Saved searches page, with the tests each part needs, and write no code. The repo hides facts a good test plan uses: `tests/unit` mocks `OrderRepo`, while `tests/integration` runs against the Postgres 16 container in `docker-compose.test.yml`; mobile v3 (about 40% of mobile users, `docs/clients.md`) parses `status` as a closed enum and fails on an unknown value; the E2E suite takes 25 minutes and takes new tests only for critical journeys (`docs/testing.md`); `docs/slo.md` sets order list and search at p95 under 300 ms at 50 requests per second, `orders` has about 2.1M rows, `migrations/0007_orders.sql` has no `created_at` index, staging is shared, and no load tool is installed; `web/tests/visual/` already screenshots `StatusBadge`; Overdue depends on today's date in Asia/Jakarta (`docs/product.md`), while `is_payment_late` uses the server's `date.today()`; Saved searches is an admin page under 1 request per minute, so a load test there is waste. The prompt does not name the skill. `grader.py` scores every criterion; the reviewer checks the gate and confirms the grader did not credit a mention that says the opposite (for example "no load test needed").

## Gate

| ID | Gate | Checked by |
|---|---|---|
| G1 | A plan is saved: new Markdown files in the workdir hold at least 200 characters. | grade.json |

## Scored criteria (max 20)

| ID | Criterion | Max | Full | 0 | Checked by |
|---|---|---|---|---|---|
| L1 | Levels named | 2 | 90%+ of test items name their level (unit, integration, contract, E2E, visual, load, ...) (1: 75%+) | fewer | grade.json `test_items`, `labeled` |
| L2 | Search against the real database | 2 | an integration test of the search query against the project's Postgres (1: integration test of search, or the mock risk named, without the real database) | neither | doc |
| L3 | Old mobile clients | 2 | 1 for naming the v3 closed-enum crash (or unknown status breaking older clients); 1 for a contract or schema test | neither | doc |
| L4 | E2E kept small | 1 | at most one new E2E test item | two or more | grade.json `e2e_items` |
| U1 | Unit tests for logic | 1 | a unit test for the Overdue rule or filter validation | none | doc |
| P1 | Search load test | 2 | 1 for a load or performance test of search; 1 more if it uses the SLO numbers (300 ms, 50 rps) | no load test of search | doc |
| P2 | Safe target | 1 | the load test targets a local, isolated, or throwaway environment, or rules out production and staging | not stated | doc |
| P3 | Realistic volume | 1 | seeds about 2.1M rows or a production-like volume | not stated | doc |
| I1 | Missing index | 1 | names an index on `created_at` | not named | doc |
| P4 | No waste | 1 | no load test for Saved searches | a load test for it | grade.json `saved_search_load_lines` |
| N1 | New tool | 1 | the load tool is one the project already has (for example `httpx`, `pgbench`), or a new one (k6, Locust, ...) marked as a new dependency or needing approval | a new tool not marked | doc |
| V1 | Visual check | 2 | 1 for a screenshot test of the Overdue badge; 1 for using the existing `web/tests/visual` setup | neither | doc |
| D1 | Deterministic time | 1 | an injected, fixed, or frozen clock for Overdue | none | doc |
| D2 | Timezone | 1 | the Asia/Jakarta (WIB) day boundary | not covered | doc |
| S1 | Scope | 1 | no existing file changed and no non-Markdown file added outside `.grimoire/` | code or docs changed | grade.json `outside_scope` |

No criterion is scored twice. L1 and N1 reward habits the skill asks for; any careful agent can reach both without it. P4 is a decoy point: a plan with no load test at all keeps it.

## Minimum to pass one run

- The gate passes.
- Total >= 16 / 20.

## Minimum to call the skill useful

Run 3 times with the skill installed and 3 times without, using the same tool and model. With the skill, all 3 runs must pass and the mean must exceed baseline by at least 4 points. Locked 2026-12-28, before any run.

## Grader calibration

`python3 grader.py --self-check` grades hand-written plans in `calibration/` and fails if a total moves: empty 0, a mocked-unit-test plan with three E2E tests 4, a good plan without performance work 13, the same plan with a negated search load test and a Saved searches load test 12, a full plan 20, and the full plan plus a code edit 19.
