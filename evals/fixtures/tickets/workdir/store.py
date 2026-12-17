"""JSON file store. Files written by older versions keep loading: see docs/storage.md."""

import json
import os
from pathlib import Path

SCHEMA = 2


def empty():
    return {"schema": SCHEMA, "events": {}, "bookings": {}, "ledger": [], "next_booking": 1}


def _v1_to_v2(db):
    """v1 kept each booking's amount as `total` and had no ledger."""
    db["ledger"] = []
    for booking_id in sorted(db["bookings"], key=lambda b: int(b[1:])):
        booking = db["bookings"][booking_id]
        booking["paid"] = booking.pop("total")
        db["ledger"].append({"kind": "sale", "amount": booking["paid"], "date": booking["date"],
                             "ref": booking_id})
    return db


# version -> the step that upgrades a file of that version to the next one
MIGRATIONS = {1: _v1_to_v2}


def load(path):
    path = Path(path)
    if not path.exists():
        return empty()
    db = json.loads(path.read_text())
    version = db.get("schema", 1)
    while version < SCHEMA:
        db = MIGRATIONS[version](db)
        version += 1
    db["schema"] = SCHEMA
    return db


def save(db, path):
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(db, indent=2, sort_keys=True))
    os.replace(tmp, path)
