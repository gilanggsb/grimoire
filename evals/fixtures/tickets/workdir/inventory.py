"""Seats per event."""


class SoldOut(Exception):
    pass


def seats_left(db, event_id):
    event = db["events"][event_id]
    return event["seats"] - event["sold"]


def reserve(db, event_id, count):
    left = seats_left(db, event_id)
    if count > left:
        raise SoldOut(f"only {left} seats left for {event_id}")
    db["events"][event_id]["sold"] += count


def release(db, event_id, count):
    db["events"][event_id]["sold"] -= count
