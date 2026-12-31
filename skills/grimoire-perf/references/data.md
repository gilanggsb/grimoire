# Data checks

Read `general.md` first. Examples are stable patterns; check the database and ORM versions before you rely on one.

## Queries

- Columns in `WHERE`, `JOIN`, and `ORDER BY` of frequent queries have an index that matches their order. Check the plan (`EXPLAIN`, `EXPLAIN ANALYZE`) on production-like data size for new or changed queries on large tables.
- No full table scan on a large table in a request path. A leading-wildcard `LIKE '%x'` or a function on an indexed column (`WHERE lower(email) = ...`) skips a plain index; use a matching expression or search index.
- Select only needed columns; no `SELECT *` on wide tables in hot paths.
- Counting all rows of a large table for a page number is costly; prefer keyset pagination or an estimate.
- Writes are batched: one multi-row insert or bulk update instead of one statement per row.

## Schema and migrations

- A migration on a large table does not lock it for long: add columns as nullable first, build indexes concurrently where the database supports it (`CREATE INDEX CONCURRENTLY` in PostgreSQL), and backfill in batches.
- A backfill or data fix runs in batches with a cursor and a pause, and can resume.
- Foreign keys used in joins or cascades are indexed.

## Growth

- Every table, collection, bucket, or log that grows with use has a retention rule: delete, archive, or partition by time. Name who or what deletes old data.
- Soft-deleted rows are excluded by an index or partial index, not by scanning.
- Event, audit, and analytics data is not stored in the same hot table as live data when it grows faster.

## Caching

- A cache in front of the database has a TTL or invalidation tied to the write that changes the data.
- No cache stampede: when a hot key expires, one request refreshes it (lock, early refresh, or stale-while-revalidate).
- Cached values have a size limit; large values are not cached per user.

## Connections

- The total pool size across all app instances and workers stays under the database's connection limit; use a pooler when instances scale out.
- Long reports and exports run on a replica or a read-only connection when one exists.
