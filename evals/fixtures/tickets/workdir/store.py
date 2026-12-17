"""JSON file store: one file holds every event and booking."""

import json
import os
from pathlib import Path


def empty():
    return {"events": {}, "bookings": {}, "next_booking": 1}


def load(path):
    path = Path(path)
    if not path.exists():
        return empty()
    return json.loads(path.read_text())


def save(db, path):
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(db, indent=2, sort_keys=True))
    os.replace(tmp, path)
