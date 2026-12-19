"""JSON file store. Files written by older versions keep loading: see docs/storage.md."""

import json
import os
from pathlib import Path

SCHEMA = 4


def empty():
    return {"schema": SCHEMA, "events": {}, "bookings": {}, "ledger": [], "outbox": [], "next_booking": 1}


def _v1_to_v2(db):
    """v1 kept each booking's amount as `total` and had no ledger."""
    db["ledger"] = []
    for booking_id in sorted(db["bookings"], key=lambda b: int(b[1:])):
        booking = db["bookings"][booking_id]
        booking["paid"] = booking.pop("total")
        db["ledger"].append({"kind": "sale", "amount": booking["paid"], "date": booking["date"],
                             "ref": booking_id})
    return db


def _v2_to_v3(db):
    """v3 adds the receipts outbox and stores each event's `sold_out` flag."""
    db["outbox"] = []
    for event in db["events"].values():
        event["sold_out"] = event["sold"] >= event["seats"]
    return db


def _v3_to_v4(db):
    """v4 counts the tickets returned on each booking."""
    for booking in db["bookings"].values():
        booking["returned"] = 0
    return db


# version -> the step that upgrades a file of that version to the next one
MIGRATIONS = {1: _v1_to_v2, 2: _v2_to_v3, 3: _v3_to_v4}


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
