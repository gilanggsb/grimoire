"""Refunds: return some tickets of a booking. Each refund is its own record, so past sales never change."""

import bookings
import inventory
import money

FEE_PERCENT = 10


def refunded_tickets(db, booking_id):
    return sum(r["tickets"] for r in db.get("refunds", []) if r["booking"] == booking_id)


def refund(db, booking_id, count, day):
    booking = db["bookings"].get(booking_id)
    if booking is None:
        raise bookings.BookingError(f"no booking {booking_id}")
    event = db["events"][booking["event"]]
    done = refunded_tickets(db, booking_id)
    left = booking["tickets"] - done
    if count < 1 or count > left:
        raise bookings.BookingError(f"can refund 1 to {left} tickets of {booking_id}")
    if day > event["date"] and not event["cancelled"]:
        raise bookings.BookingError(f"event {booking['event']} is over")
    gross = sum(bookings.ticket_prices(db, booking_id)[done:done + count])
    fee = 0 if event["cancelled"] else money.pct_half_up(gross, FEE_PERCENT)
    inventory.release(db, booking["event"], count)
    record = {"booking": booking_id, "tickets": count, "gross": gross, "fee": fee,
              "paid_back": gross - fee, "date": day}
    db.setdefault("refunds", []).append(record)
    return record
