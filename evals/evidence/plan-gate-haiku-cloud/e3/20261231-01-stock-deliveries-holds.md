<!-- plan
status: draft
phase: 1 of 1
-->
# Plan: Stock deliveries and order holds

_Run or resume: load the grimoire-plan skill, read its `references/plan-execute.md`. Each `Read first` path names its skill._

**Goal:** Let the warehouse record deliveries (add stock), reserve units for an order, and release a reservation when an order is cancelled, so available stock stays correct.
**Branch:** feat/stock-deliveries-holds
**Commits:** one per task on this branch (`T<n>: <summary>`), no push
**Approach:** Three functions in `ledger.py` that mutate the ledger in place and return the new count; thin CLI subcommands and docs rows on top. Rejected: a separate order table (no order data exists yet; adds a schema and a migration without approval).
**Assumptions:** `receive` returns the new quantity; `reserve` and `release` return the new reserved count; units must be an int >= 1 (bool rejected); an unknown sku is created by `receive` with reserved 0; `reserve` and `release` on an unknown sku raise ValueError; invalid input raises ValueError, which the CLI already maps to exit 1.
**Decided:** `reserve` beyond available stock raises ValueError and changes nothing (coordinator decision).
**Out of scope:** per-order records or order IDs; backorders (rejected: over-reserve raises); undoing a receive; changing `quantity`, `reserved`, or `available`; a migration of existing `ledger.json` files (the entry shape does not change).
**Security:** none: local JSON file and CLI, no auth, network, or secrets.
**Created:** 2026-12-31 (UTC)
**Updated:** 2026-12-31 00:45 (UTC)

## Tasks

### [ ] T1. `receive` and `release` in ledger.py

- Waits on: none
- Read first: grimoire/references/code-rules.md, grimoire/references/code-rules-edge-cases.md
- Files: ledger.py (edit), tests/test_ledger.py (edit)
- Interface: `receive(ledger, sku, units) -> int`; `release(ledger, sku, units) -> int`
- Test: `test_receive_adds_to_quantity`: sku with quantity 5 receives 3, quantity 8, returns 8
- Test: `test_receive_creates_unknown_sku`: empty ledger receives 4, quantity 4, reserved 0
- Test: `test_release_lowers_reserved`: reserved 2 releases 1, reserved 1, returns 1
- Test: `test_release_more_than_reserved_raises`: reserved 1 releases 2, ValueError, ledger unchanged
- Edge cases: units 0, negative, float, or bool to either function: ValueError, ledger unchanged; `release` on an unknown sku: ValueError; `receive` never touches `reserved`.
- Verify: `scripts/check.sh` -> all tests pass, including the four new ones

### [ ] T2. `reserve` in ledger.py

- Waits on: T1
- Read first: grimoire/references/code-rules.md, grimoire/references/code-rules-edge-cases.md
- Files: ledger.py (edit), tests/test_ledger.py (edit)
- Interface: `reserve(ledger, sku, units) -> int`
- Test: `test_reserve_within_available`: quantity 5, reserved 1, reserve 3, reserved 4, returns 4
- Test: `test_reserve_exact_available`: quantity 5, reserved 0, reserve 5, available 0
- Test: `test_reserve_over_available_raises`: quantity 5, reserved 1, reserve 5 raises ValueError; reserved stays 1
- Edge cases: units 0, negative, float, or bool: ValueError, ledger unchanged; unknown sku: ValueError; reserve over available: ValueError, ledger unchanged.
- Verify: `scripts/check.sh` -> all tests pass

### [ ] T3. CLI subcommands and docs for the three operations

- Waits on: T1, T2
- Read first: grimoire/references/code-rules.md, grimoire/references/code-rules-edge-cases.md
- Files: cli.py (edit), docs/operations.md (edit), tests/test_cli.py (new)
- Interface: `receive <sku> <units>`, `reserve <sku> <units>`, `release <sku> <units>`; each returns `changed=True` and prints the value its function returns
- Test: `test_cli_receive_saves_quantity`: run `cli.main(["receive", "ABC", "3"])` with `LEDGER_FILE` set to a temp file; file holds quantity 3; exit 0
- Test: `test_cli_reserve_then_release`: receive 5, reserve 2, release 1; `available ABC` prints 4
- Test: `test_cli_bad_units_exit_1`: `receive ABC x` and `reserve ABC 0` return 1 and write nothing
- Edge cases: non-integer units string: exit 1 via ValueError; missing argument: exit per existing behaviour, not changed here (pre-existing `IndexError` path, noted, not fixed).
- Verify: `scripts/check.sh` -> all tests pass; `python3 cli.py receive X 2` in a temp dir -> prints `2`

docs/operations.md gets three rows (one per operation) in the same task, so no operation ships without all three places.

## Review focus

- Over-reserve silently corrupts `available`: covered by T2 `test_reserve_over_available_raises`
- Bad units (0, negative, bool, string) corrupt counts: covered by T1 and T3 tests
- CLI saves a partial change on error: covered by T3 test `test_cli_bad_units_exit_1`

## Later phases (optional)

- Phase 2: order records keyed by order ID, so a cancel releases exactly what that order held - plan after phase 1 ships
