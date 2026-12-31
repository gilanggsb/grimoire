# Backend checks

Read `general.md` first. Examples are stable patterns; check the project's framework version before you rely on one.

## Requests

- A list endpoint has pagination or a hard limit, and a max page size the client cannot raise. Prefer keyset (cursor) pagination for large or changing tables.
- No N+1: data for a list is loaded in one query, a join, or a batched lookup. ORM example: eager load the relation (`select_related` / `prefetch_related` in Django, `includes` in Rails, `include` or `with` in Prisma, Sequelize, Laravel).
- Responses carry only the fields the client needs. Large payloads stream or paginate instead of loading all rows into memory.
- Request bodies and uploads have a size limit, checked before the whole body is read.
- Expensive results that many requests share are cached with a TTL and a key that includes everything that changes the result (user, locale, filters).

## Async and threads

- No blocking call on an event loop. Node: no `fs.*Sync`, `crypto` sync calls, or big `JSON.parse` in a handler. Python async: no `requests` or `time.sleep` inside `async def`; use the async client and `asyncio.sleep`.
- Independent awaits run together (`Promise.all`, `asyncio.gather`, `errgroup`) with a cap on how many run at once.
- Every started task, goroutine, or promise is awaited, cancelled, or owned by a supervisor. Go example: a goroutine that sends on a channel nobody reads leaks; pass a `context` and select on `ctx.Done()`.

## Connections and resources

- One shared client or pool per process for databases, HTTP, and caches, not one per request. Pool size fits the database's connection limit across all instances.
- Connections, cursors, and response bodies close on every path. Go: `defer resp.Body.Close()`. Java: try-with-resources. Python: `with`.
- Outgoing HTTP calls set connect and read timeouts. Many default clients wait forever.

## Background work

- Work longer than a request should take moves to a job or queue, and the request returns a status the client can poll or subscribe to.
- Jobs are idempotent and retry with a limit. A failed job goes to a dead-letter queue or a failure log, not an endless retry.
- Scheduled jobs process data in batches with a cursor, so one run never loads the whole table.
- A consumer acknowledges a message only after the work is done, and has a max in-flight count.

## Locks and transactions

- Transactions are short: no network call or user wait inside one.
- Rows are locked in a consistent order to avoid deadlocks. A lock or lease has an expiry.

## Memory

- No module-level list, map, or cache that grows per request without a limit.
- Large files and exports are written as a stream, not built as one string or buffer.
