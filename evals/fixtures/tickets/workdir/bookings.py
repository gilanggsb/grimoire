"""Bookings: a number of tickets for one event, paid in full when booked."""

import inventory
import money

GROUP_SIZE = 4
GROUP_DISCOUNT = 10  # percent off the whole booking


class BookingError(Exception):
    pass


def book(db, event_id, count, day):
    event = db["events"].get(event_id)
    if event is None:
        raise BookingError(f"no event {event_id}")
    if event["cancelled"]:
        raise BookingError(f"event {event_id} is cancelled")
    if day > event["date"]:
        raise BookingError(f"event {event_id} is over")
    if count < 1:
        raise BookingError("count must be at least 1")
    inventory.reserve(db, event_id, count)
    paid = event["price"] * count
    if count >= GROUP_SIZE:
        paid -= money.pct(paid, GROUP_DISCOUNT)
    booking_id = f"B{db['next_booking']}"
    db["next_booking"] += 1
    db["bookings"][booking_id] = {"event": event_id, "tickets": count, "paid": paid, "date": day}
    return booking_id


def ticket_prices(db, booking_id):
    """What each ticket of a booking cost, after any discount."""
    booking = db["bookings"][booking_id]
    return money.split(booking["paid"], booking["tickets"])
