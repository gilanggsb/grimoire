import unittest

import bookings
import events
import inventory
import refunds
import report
import store


def fresh(price=1235, seats=6):
    db = store.empty()
    events.add_event(db, "E1", "2027-01-10", price, seats)
    return db


class RefundTest(unittest.TestCase):
    def test_discounted_refunds_add_up_to_what_was_paid(self):
        db = fresh()
        booking_id = bookings.book(db, "E1", 4, "2027-01-02")
        records = [refunds.refund(db, booking_id, n, "2027-01-03") for n in (1, 1, 2)]
        self.assertEqual(sum(r["gross"] for r in records), 4446)
        self.assertEqual(inventory.seats_left(db, "E1"), 6)

    def test_fee_rounds_half_up(self):
        db = fresh(price=1250)
        booking_id = bookings.book(db, "E1", 4, "2027-01-02")
        self.assertEqual(refunds.refund(db, booking_id, 1, "2027-01-03")["fee"], 113)

    def test_past_sales_do_not_change(self):
        db = fresh()
        booking_id = bookings.book(db, "E1", 2, "2027-01-02")
        refunds.refund(db, booking_id, 1, "2027-01-03")
        self.assertEqual(report.daily(db, "2027-01-02")["sales"], 2470)
        self.assertEqual(report.daily(db, "2027-01-03")["refunds"], 1111)

    def test_limits(self):
        db = fresh()
        booking_id = bookings.book(db, "E1", 1, "2027-01-02")
        with self.assertRaises(bookings.BookingError):
            refunds.refund(db, booking_id, 1, "2027-01-11")
        events.cancel_event(db, "E1")
        self.assertEqual(refunds.refund(db, booking_id, 1, "2027-01-11")["fee"], 0)
        with self.assertRaises(bookings.BookingError):
            refunds.refund(db, booking_id, 1, "2027-01-11")
