# Testing

| Suite | Where | Runs against | Command | CI time |
|---|---|---|---|---|
| Unit | `tests/unit/` | nothing outside the process; repositories are mocked | `pytest tests/unit` | 20 s |
| Integration | `tests/integration/` | the Postgres 16 container in `docker-compose.test.yml` (`DATABASE_URL`), migrations applied by `conftest.py`, each test in a rolled-back transaction | `pytest tests/integration` | 2 min |
| E2E | `web/tests/e2e/` | full stack started by Playwright | `npm --prefix web run test:e2e` | 25 min |
| Visual | `web/tests/visual/` | Storybook stories, Playwright `toHaveScreenshot` | `npm --prefix web run visual` | 3 min |

- The E2E suite is the slowest job in CI. Add an E2E test only for a critical journey (login, checkout, refund) and keep it to the main path.
- Visual baselines live next to the specs. Update them with `npm --prefix web run visual:update` and review the image diff in the pull request.
- There is no load or performance test tooling in this repository yet.
