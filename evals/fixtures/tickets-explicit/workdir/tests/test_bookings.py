import unittest

import bookings
import events
import inventory
import report
import store


def fresh():
    db = store.empty()
    events.add_event(db, "E1", "2027-01-10", 1235, 6)
    return db


class BookingTest(unittest.TestCase):
    def test_single_booking_pays_full_price(self):
        db = fresh()
        booking_id = bookings.book(db, "E1", 2, "2027-01-02")
        self.assertEqual(db["bookings"][booking_id]["paid"], 2470)
        self.assertEqual(inventory.seats_left(db, "E1"), 4)

    def test_group_discount(self):
        db = fresh()
        booking_id = bookings.book(db, "E1", 4, "2027-01-02")
        self.assertEqual(db["bookings"][booking_id]["paid"], 4446)
        self.assertEqual(db["ledger"][-1], {"kind": "sale", "amount": 4446, "date": "2027-01-02", "ref": booking_id})

    def test_sold_out(self):
        db = fresh()
        bookings.book(db, "E1", 6, "2027-01-02")
        self.assertTrue(db["events"]["E1"]["sold_out"])
        with self.assertRaises(inventory.SoldOut):
            bookings.book(db, "E1", 1, "2027-01-02")

    def test_cancelled_or_past_event(self):
        db = fresh()
        with self.assertRaises(bookings.BookingError):
            bookings.book(db, "E1", 1, "2027-01-11")
        events.cancel_event(db, "E1")
        with self.assertRaises(bookings.BookingError):
            bookings.book(db, "E1", 1, "2027-01-02")

    def test_daily_report(self):
        db = fresh()
        bookings.book(db, "E1", 1, "2027-01-02")
        bookings.book(db, "E1", 4, "2027-01-02")
        bookings.book(db, "E1", 1, "2027-01-03")
        totals = report.daily(db, "2027-01-02")
        self.assertEqual(totals["sales"], 5681)
        self.assertEqual(totals["bookings"], 2)
