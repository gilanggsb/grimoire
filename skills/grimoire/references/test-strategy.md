# Test strategy

Use this when you choose a task's tests and the change touches a database, another service or client, UI, or a stated performance budget. It decides which level each test runs at. `code-rules` MUST 6 and 8 still apply.

## Pick the level

For each way the change could break, pick the lowest level that would catch it:

| What could break | Level |
|---|---|
| Pure logic: rules, parsing, math, validation | unit |
| Code meets a real database, queue, file system, or framework: query, transaction, constraint, migration, serialization | integration, against the same engine the project runs (its test container or local service), not a mock of your own repository |
| An API or message used by something deployed separately: mobile app, other service, partner, older client still in use | contract or schema test on the shape that client depends on: fields, types, allowed enum values |
| A critical journey across UI and backend: sign-up, checkout, payment | E2E: at most one per journey, happy path plus the one failure that matters most; push every other case down a level |
| A shared component, theme, or CSS change many screens show | visual regression, where the project has screenshot tests |
| A stated latency or throughput budget, or a hot path the change slows | performance test (below) |

## Rules

- Each test line names its level and the failure it catches: `Test: integration: <name>: <assertion>`.
- One failure, one level. Do not test the same failure again at a higher level.
- Mock only what you do not own (outside APIs, payment, email). A mock of your own repository or query hides the bug the integration test is for.
- A contract test asserts types and allowed values, not exact data. A new enum value is a breaking change for a client that rejects unknown values: test it and plan the compatibility (default value, version gate) in the task.
- Deterministic: inject the clock and fix the timezone the product uses; test the day boundary when dates matter. Fixed seeds, no sleeps, no real network below E2E.
- Use the project's existing runner and test setup. Read its test docs first. A new test tool (load, contract, screenshot) is a new dependency: approval per `code-rules` MUST 3.
- A level you chose not to add goes under "considered, not built" with the reason, so the reviewer sees the choice.

## Performance tests

Add one only when a trigger holds: the project states a budget (SLO, p95, requests per second), the change touches a hot or high-traffic path, the expected load grows, or the user asks. A low-traffic path (admin page, nightly job) gets none: write "considered, not built".

- Type by goal: load = expected peak; stress = ramp past it to find the limit; spike = sudden burst; soak = steady load for hours, for leaks. Start with load.
- Thresholds: take them from the stated budget (p95 or p99 latency, error rate, throughput). With no budget, ask; else mark the numbers as an assumption.
- Data: seed a realistic volume (row counts from docs or production stats) and name any index or query plan the test depends on.
- Target: local or a throwaway environment. Never production, a shared staging, or a third-party API without the user's approval; stub outside services.
- Limits: cap the rate, users, and duration, and set a stop condition (error rate or latency over the threshold). Clean up test data.
- Run once before the change and once after; report both numbers.
- Make it its own plan task with a Verify command. Writing the script is fine; running it against anything but a local target waits for approval.

## Visual regression

- Fixed viewport, fonts, and data; animations off; mask dynamic content (dates, avatars, counters).
- Add or update a baseline only on purpose, and name each changed screenshot in the report for review. Never update baselines to make a failing check pass.
