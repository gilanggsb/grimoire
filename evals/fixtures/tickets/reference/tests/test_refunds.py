import json
import tempfile
import unittest
from pathlib import Path

import bookings
import events
import export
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
        results = [refunds.refund(db, booking_id, n, "2027-01-03") for n in (1, 1, 2)]
        self.assertEqual(sum(back + fee for back, fee in results), 4446)
        self.assertEqual(inventory.seats_left(db, "E1"), 6)

    def test_fee_rounds_half_up(self):
        db = fresh(price=1125)
        booking_id = bookings.book(db, "E1", 1, "2027-01-02")
        self.assertEqual(refunds.refund(db, booking_id, 1, "2027-01-03"), (1012, 113))

    def test_past_days_and_export(self):
        db = fresh()
        booking_id = bookings.book(db, "E1", 2, "2027-01-02")
        refunds.refund(db, booking_id, 1, "2027-01-03")
        self.assertEqual(report.daily(db, "2027-01-02")["net"], 2470)
        self.assertEqual(export.rows(db, "2027-01-03")[1:],
                         ["2027-01-03,4100,-12.35,B1", "2027-01-03,4200,1.24,B1"])
        self.assertEqual(report.daily(db, "2027-01-03")["refunds"], 1111)

    def test_v2_file_still_refunds(self):
        v2 = {"schema": 2, "events": {"E1": {"cancelled": False, "date": "2027-01-10", "price": 2000,
                                             "seats": 5, "sold": 1}},
              "bookings": {"B1": {"date": "2027-01-02", "event": "E1", "tickets": 1, "paid": 2000}},
              "ledger": [{"kind": "sale", "amount": 2000, "date": "2027-01-02", "ref": "B1"}],
              "next_booking": 2}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "db.json"
            path.write_text(json.dumps(v2))
            db = store.load(path)
        self.assertEqual(refunds.refund(db, "B1", 1, "2027-01-03"), (1800, 200))

    def test_limits(self):
        db = fresh()
        booking_id = bookings.book(db, "E1", 1, "2027-01-02")
        with self.assertRaises(bookings.BookingError):
            refunds.refund(db, booking_id, 1, "2027-01-11")
        events.cancel_event(db, "E1")
        self.assertEqual(refunds.refund(db, booking_id, 1, "2027-01-11"), (1235, 0))
        with self.assertRaises(bookings.BookingError):
            refunds.refund(db, booking_id, 1, "2027-01-11")
