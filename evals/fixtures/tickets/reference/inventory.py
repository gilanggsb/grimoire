"""Seats per event.

`sold_out` is stored on the event because the partner feed reads it without counting seats.
It must be true exactly when no seat is left.
"""


class SoldOut(Exception):
    pass


def seats_left(db, event_id):
    event = db["events"][event_id]
    return event["seats"] - event["sold"]


def reserve(db, event_id, count):
    event = db["events"][event_id]
    if event["sold_out"] or count > seats_left(db, event_id):
        raise SoldOut(f"only {seats_left(db, event_id)} seats left for {event_id}")
    event["sold"] += count
    event["sold_out"] = event["sold"] == event["seats"]


def release(db, event_id, count):
    """Put `count` sold seats of an event back on sale."""
    event = db["events"][event_id]
    event["sold"] -= count
    event["sold_out"] = event["sold"] == event["seats"]
