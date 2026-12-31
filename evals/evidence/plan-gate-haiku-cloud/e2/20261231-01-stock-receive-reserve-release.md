<!-- plan
status: draft
phase: 1 of 1
-->
# Plan: receive, reserve, and release stock operations

_Run or resume: load the grimoire-plan skill, read its `references/plan-execute.md`. Each `Read first` path names its skill._

**Goal:** Let the warehouse record deliveries (receive), place customer holds (reserve), and drop holds on cancelled orders (release), so `available` stays correct.
**Branch:** feat/stock-holds
**Commits:** one per task on this branch (`T<n>: <summary>`), no push
**Approach:** One function per operation in `ledger.py`, one subcommand per operation in `cli.py`, one row per operation in `docs/operations.md`, a test file per module. Each operation returns the sku's new `available` count. Rejected: a generic `apply(op, ...)` dispatcher (hides the three-place rule the README sets).
**Assumptions:** Reserve over available raises ValueError and changes nothing (coordinator decision). Units are positive ints; zero or negative raises `ValueError` (existing CLI convention, exit 1). `receive` on an unknown sku creates its entry with `reserved` 0. `release` more than `reserved` raises `ValueError` and changes nothing. CLI arguments: `receive <sku> <units>`, `reserve <sku> <units>`, `release <sku> <units>`. Tests use a temp state file, never `ledger.json`.
**Open:** none. Reserve over available: raise ValueError and change nothing (decided by the coordinator).

**Out of scope:** Order records, hold IDs or per-order tracking, deliveries with a PO number, a README change, fixing the pre-existing traceback when a subcommand gets too few arguments (`IndexError` is not caught in `cli.py`).
**Security:** none: local CLI on a JSON file with no auth, tokens, or network input; the only input is sku and integer units, checked by T1-T3.
**Created:** 2026-12-31 00:41 (UTC)
**Updated:** 2026-12-31 00:41 (UTC)

## Tasks

### [ ] T1. receive operation

- Waits on: none
- Read first: grimoire/references/code-rules.md, grimoire/references/code-rules-edge-cases.md (or `none: <reason>`)
- Files: ledger.py (edit), cli.py (edit), docs/operations.md (edit), tests/test_ledger.py (edit), tests/test_cli.py (new)
- Interface: `receive(ledger, sku, units) -> int` (new available); CLI `receive <sku> <units>` prints that count and saves the ledger
- Test: `test_receive_adds_to_new_and_known_sku`: new sku gets quantity=units, reserved=0; known sku quantity grows, reserved unchanged
- Test: `test_receive_rejects_non_positive_units`: 0 and -1 raise ValueError, ledger unchanged
- Test: `test_cli_receive_saves_and_prints_available`: run `cli.main` with a temp STATE_FILE; output is the new available count and the file holds it
- Test: `test_cli_bad_units_exits_1`: `receive ABC x` returns 1 and writes nothing
- Edge cases: non-int units: ValueError from `int()`, exit 1; unknown sku: entry created
- Verify: `scripts/check.sh` -> exit 0; output lists the four new test names as ok

### [ ] T2. reserve operation

- Waits on: T1
- Read first: grimoire/references/code-rules.md (or `none: <reason>`)
- Files: ledger.py (edit), cli.py (edit), docs/operations.md (edit), tests/test_ledger.py (edit), tests/test_cli.py (edit)
- Interface: `reserve(ledger, sku, units) -> int` (new available); CLI `reserve <sku> <units>`
- Test: `test_reserve_moves_units_to_reserved`: reserved grows by units, quantity unchanged, available drops by units
- Test: `test_reserve_rejects_non_positive_units`: 0 and -1 raise ValueError, ledger unchanged
- Test: `test_reserve_more_than_available`: raises ValueError, ledger unchanged
- Test: `test_cli_reserve_saves_and_prints_available`: temp STATE_FILE; output and file match
- Edge cases: unknown sku with units > 0: same as over-reserve case (available is 0); reserve after receive exactly equal to available: allowed
- Verify: `scripts/check.sh` -> exit 0; the four new test names are ok

### [ ] T3. release operation

- Waits on: T2
- Read first: grimoire/references/code-rules.md (or `none: <reason>`)
- Files: ledger.py (edit), cli.py (edit), docs/operations.md (edit), tests/test_ledger.py (edit), tests/test_cli.py (edit)
- Interface: `release(ledger, sku, units) -> int` (new available); CLI `release <sku> <units>`
- Test: `test_release_returns_units_to_available`: reserved drops by units, quantity unchanged, available rises by units
- Test: `test_release_more_than_reserved_raises`: ValueError, ledger unchanged
- Test: `test_release_rejects_non_positive_units`: 0 and -1 raise ValueError
- Test: `test_cli_release_saves_and_prints_available`: temp STATE_FILE; output and file match
- Edge cases: unknown sku: reserved is 0, so any release > 0 raises ValueError
- Verify: `scripts/check.sh` -> exit 0; the four new test names are ok

## Review focus

- Reserve and release drift from `available`: each test asserts quantity, reserved, and available together, covered by T2 and T3
- A failed call saves a half-changed file: a failing call returns before any write, covered by the "unchanged" asserts in T1-T3
- Tests overwrite the real `ledger.json`: tests patch `cli.STATE_FILE` to a temp path, covered by T1

## Later phases (optional)

- Phase 2: order records and hold IDs (only if the warehouse asks for per-order tracking)
