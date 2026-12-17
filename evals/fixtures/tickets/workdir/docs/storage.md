# Storage

All state is one JSON file. Customers keep their files for years, so a file written by any older version must keep
working.

- `store.SCHEMA` is the current file version. `store.load` upgrades an older file one step at a time with
  `store.MIGRATIONS`, and `store.save` writes the current version.
- When you add a top-level key or a field to an event or booking, bump `SCHEMA` and add a migration step that fills
  it in for old files.
- `tests/data/` keeps one file of each older version, and `tests/test_store.py` loads each one.
