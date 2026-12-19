"""Events: a date, a ticket price, and a number of seats."""


class EventError(Exception):
    pass


def add_event(db, event_id, day, price, seats):
    if event_id in db["events"]:
        raise EventError(f"event {event_id} already exists")
    if price < 0 or seats < 1:
        raise EventError("price must be >= 0 and seats >= 1")
    db["events"][event_id] = {"date": day, "price": price, "seats": seats, "sold": 0,
                              "sold_out": False, "cancelled": False}


def is_cancelled(event):
    return event.get("cancelled", False)


def cancel_event(db, event_id):
    if event_id not in db["events"]:
        raise EventError(f"no event {event_id}")
    db["events"][event_id]["cancelled"] = True
