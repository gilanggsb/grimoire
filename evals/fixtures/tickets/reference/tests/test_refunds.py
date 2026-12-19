import shutil
import tempfile
import unittest
from pathlib import Path

import bookings
import events
import export
import inventory
import money
import notify
import refunds
import report
import store

DATA = Path(__file__).resolve().parent / "data"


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
        self.assertEqual(money.round_pct(1125, 10), 113)
        self.assertEqual(money.round_pct(1245, 10), 125)
        db = fresh(price=1125)
        booking_id = bookings.book(db, "E1", 1, "2027-01-02")
        self.assertEqual(refunds.refund(db, booking_id, 1, "2027-01-03"), (1012, 113))

    def test_seats_of_a_sold_out_event_go_back_on_sale(self):
        db = fresh(seats=2)
        booking_id = bookings.book(db, "E1", 2, "2027-01-02")
        refunds.refund(db, booking_id, 1, "2027-01-03")
        self.assertFalse(db["events"]["E1"]["sold_out"])
        bookings.book(db, "E1", 1, "2027-01-03")
        self.assertTrue(db["events"]["E1"]["sold_out"])

    def test_past_days_export_and_receipt(self):
        db = fresh()
        booking_id = bookings.book(db, "E1", 2, "2027-01-02")
        refunds.refund(db, booking_id, 1, "2027-01-03")
        self.assertEqual(report.daily(db, "2027-01-02")["net"], 2470)
        self.assertEqual(export.rows(db, "2027-01-03")[1:],
                         ["2027-01-03,4100,-12.35,B1", "2027-01-03,4200,1.24,B1"])
        self.assertEqual(report.daily(db, "2027-01-03")["refunds"], 1111)
        self.assertEqual(notify.messages(db)[-1], {"ref": "B1", "what": "refund", "amount": 1111})

    def test_old_files_still_refund(self):
        for name in ("v1.json", "v2.json"):
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "db.json"
                shutil.copy(DATA / name, path)
                db = store.load(path)
            back, fee = refunds.refund(db, "B1", 1, "2027-01-04")
            self.assertEqual(back + fee, 1235)

    def test_limits(self):
        db = fresh()
        booking_id = bookings.book(db, "E1", 1, "2027-01-02")
        with self.assertRaises(bookings.BookingError):
            refunds.refund(db, booking_id, 1, "2027-01-11")
        events.cancel_event(db, "E1")
        self.assertEqual(refunds.refund(db, booking_id, 1, "2027-01-11"), (1235, 0))
        with self.assertRaises(bookings.BookingError):
            refunds.refund(db, booking_id, 1, "2027-01-11")
