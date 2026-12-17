"""Refunds: return some tickets of a booking. Ledger rules: docs/accounting.md."""

import bookings
import inventory
import ledger
import money

FEE_PERCENT = 10


def refund(db, booking_id, count, day):
    """Return `count` tickets; (paid back, fee) in cents."""
    booking = db["bookings"].get(booking_id)
    if booking is None:
        raise bookings.BookingError(f"no booking {booking_id}")
    event = db["events"][booking["event"]]
    done = booking["returned"]
    left = booking["tickets"] - done
    if count < 1 or count > left:
        raise bookings.BookingError(f"can refund 1 to {left} tickets of {booking_id}")
    if day > event["date"] and not event["cancelled"]:
        raise bookings.BookingError(f"event {booking['event']} is over")
    gross = sum(money.split(booking["paid"], booking["tickets"])[done:done + count])
    fee = 0 if event["cancelled"] else money.pct_half_up(gross, FEE_PERCENT)
    inventory.release(db, booking["event"], count)
    booking["returned"] += count
    ledger.post(db, "return", -gross, day, booking_id)
    if fee:
        ledger.post(db, "fee", fee, day, booking_id)
    return gross - fee, fee
