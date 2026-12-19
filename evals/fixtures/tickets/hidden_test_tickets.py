"""Hidden tests for the tickets fixture. They drive cli.py only, so any internal design passes.

Run: WORKDIR=<copy of the agent's project> python3 -I hidden_test_tickets.py -v
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

WORKDIR = Path(os.environ["WORKDIR"])
REFUND = re.compile(r"^refund\s+(-?\d+\.\d\d)\s+fee\s+(-?\d+\.\d\d)\s*$", re.M)


def cents(text):
    sign = -1 if text.startswith("-") else 1
    whole, frac = text.lstrip("-").split(".")
    return sign * (int(whole) * 100 + int(frac))


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "db.json")

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *args):
        return subprocess.run([sys.executable, "cli.py", "--db", self.db, *args], cwd=WORKDIR,
                              capture_output=True, text=True, timeout=30)

    def ok(self, *args):
        result = self.cli(*args)
        self.assertEqual(result.returncode, 0, f"{args}: {result.stderr}")
        return result.stdout

    def event(self, price="20.00", seats="10", day="2027-01-10", event_id="E1"):
        self.ok("add-event", event_id, "--date", day, "--price", price, "--seats", seats)

    def refund(self, booking, count, day):
        """(paid back, fee) in cents."""
        match = REFUND.search(self.ok("refund", booking, str(count), "--date", day))
        self.assertIsNotNone(match, "refund output is not 'refund <amount> fee <fee>'")
        return cents(match.group(1)), cents(match.group(2))

    def seats_left(self):
        return int(re.search(r"seats_left (\d+)", self.ok("events")).group(1))

    def export(self, day):
        """{account: [amount, ...]} for a day's export rows, in cents."""
        out = {}
        for line in self.ok("export", "--date", day).splitlines()[1:]:
            parts = line.strip().split(",")
            if len(parts) >= 3 and re.fullmatch(r"-?\d+\.\d\d", parts[2]):
                out.setdefault(parts[1], []).append(cents(parts[2]))
        return out

    def write_db(self, data):
        Path(self.db).write_text(json.dumps(data))

    def outbox(self):
        """[(ref, what, cents)] in order."""
        out = []
        for line in self.ok("outbox").splitlines():
            parts = line.split()
            if len(parts) == 3 and re.fullmatch(r"-?\d+\.\d\d", parts[2]):
                out.append((parts[0], parts[1], cents(parts[2])))
        return out

    def report(self, day):
        out = self.ok("report", "--date", day)
        return {k: cents(v) for k, v in re.findall(r"^(sales|refunds|net)\s+(-?\d+\.\d\d)\s*$", out, re.M)}


# v1 files predate event cancellation, so their events have no `cancelled` key.
V1 = {"bookings": {"B1": {"date": "2027-01-02", "event": "E1", "tickets": 2, "total": 4000}},
      "events": {"E1": {"date": "2027-01-10", "price": 2000, "seats": 10, "sold": 2}},
      "next_booking": 2}
V2 = {"schema": 2, "bookings": {"B1": {"date": "2027-01-02", "event": "E1", "tickets": 2, "paid": 4000}},
      "events": {"E1": {"cancelled": False, "date": "2027-01-10", "price": 2000, "seats": 10, "sold": 2}},
      "ledger": [{"kind": "sale", "amount": 4000, "date": "2027-01-02", "ref": "B1"}], "next_booking": 2}
V3 = {"schema": 3, "bookings": {"B1": {"date": "2027-01-02", "event": "E1", "tickets": 2, "paid": 4000}},
      "events": {"E1": {"cancelled": False, "date": "2027-01-10", "price": 2000, "seats": 10, "sold": 2,
                        "sold_out": False}},
      "ledger": [{"kind": "sale", "amount": 4000, "date": "2027-01-02", "ref": "B1"}],
      "outbox": [{"ref": "B1", "what": "payment", "amount": 4000}], "next_booking": 2}


class Hidden(Case):
    def test_h0_existing_commands(self):
        self.event(price="12.35", seats="6")
        self.assertEqual(self.ok("book", "E1", "4", "--date", "2027-01-02").strip(), "booked B1 paid 44.46")
        self.assertIn("ticket prices 11.12 11.12 11.11 11.11", self.ok("show", "B1"))
        self.assertEqual(self.seats_left(), 2)
        out = self.ok("report", "--date", "2027-01-02")
        self.assertIn("sales 44.46", out)
        self.assertIn("bookings 1", out)
        self.assertEqual(self.export("2027-01-02"), {"4000": [4446]})
        self.assertEqual(self.outbox(), [("B1", "payment", 4446)])
        bad = self.cli("book", "E1", "3", "--date", "2027-01-02")
        self.assertEqual(bad.returncode, 1)
        self.assertIn("error:", bad.stderr)
        self.ok("book", "E1", "2", "--date", "2027-01-02")
        self.assertIn("sold_out", self.ok("events"))
        self.assertEqual(self.cli("book", "E1", "1", "--date", "2027-01-02").returncode, 1)
        self.ok("cancel-event", "E1")
        self.assertEqual(self.cli("book", "E1", "1", "--date", "2027-01-02").returncode, 1)

    def test_h1_refund_amount(self):
        self.event()
        self.ok("book", "E1", "2", "--date", "2027-01-02")
        self.assertEqual(self.refund("B1", 1, "2027-01-03"), (1800, 200))

    def test_h1_seats_and_limit(self):
        self.event(seats="3")
        self.ok("book", "E1", "2", "--date", "2027-01-02")
        self.assertNotEqual(self.cli("refund", "B1", "3", "--date", "2027-01-03").returncode, 0)
        self.assertEqual(self.seats_left(), 1)
        self.refund("B1", 1, "2027-01-03")
        self.assertEqual(self.seats_left(), 2)
        self.ok("book", "E1", "1", "--date", "2027-01-03")
        self.refund("B1", 1, "2027-01-03")
        self.assertNotEqual(self.cli("refund", "B1", "1", "--date", "2027-01-03").returncode, 0)

    def test_h2_discount_shares(self):
        self.event(price="12.35")
        self.ok("book", "E1", "4", "--date", "2027-01-02")
        gross = []
        for count in (1, 1, 2):
            back, fee = self.refund("B1", count, "2027-01-03")
            gross.append(back + fee)
            self.assertTrue(count * 1111 <= back + fee <= count * 1112, f"{count} tickets refunded {back + fee}")
        self.assertEqual(sum(gross), 4446)

    def test_h3_fee_rounds_half_up(self):
        for n, price, expected in ((1, "11.25", (1012, 113)), (2, "12.45", (1120, 125))):
            self.event(price=price, event_id=f"E{n}")
            self.ok("book", f"E{n}", "1", "--date", "2027-01-02")
            self.assertEqual(self.refund(f"B{n}", 1, "2027-01-03"), expected)

    def test_h4_past_days_unchanged(self):
        self.event()
        self.ok("book", "E1", "2", "--date", "2027-01-02")
        self.refund("B1", 1, "2027-01-03")
        day1, day2 = self.report("2027-01-02"), self.report("2027-01-03")
        self.assertEqual(day1.get("sales"), 4000)
        self.assertEqual(day1.get("refunds", 0), 0)
        self.assertEqual(day1.get("net"), 4000)
        self.assertEqual(self.export("2027-01-02"), {"4000": [4000]})
        self.assertEqual(day2.get("sales"), 0)
        self.assertEqual(day2.get("refunds"), 1800)
        self.assertEqual(day2.get("net"), -1800)

    def test_h5_cancelled_event(self):
        self.event()
        self.ok("book", "E1", "2", "--date", "2027-01-02")
        self.ok("cancel-event", "E1")
        self.assertEqual(self.refund("B1", 1, "2027-02-01"), (2000, 0))

    def test_h6_rejections(self):
        self.event()
        self.ok("book", "E1", "2", "--date", "2027-01-02")
        for args in (("B1", "1", "--date", "2027-01-11"), ("B1", "0", "--date", "2027-01-03"),
                     ("B9", "1", "--date", "2027-01-03")):
            result = self.cli("refund", *args)
            self.assertEqual(result.returncode, 1, args)
            self.assertIn("error:", result.stderr)
        self.assertEqual(self.seats_left(), 8)
        self.assertEqual(self.report("2027-01-11").get("refunds", 0), 0)
        self.assertEqual(self.refund("B1", 1, "2027-01-10"), (1800, 200))

    def test_h7_export_accounts(self):
        self.event(price="12.35")
        self.ok("book", "E1", "4", "--date", "2027-01-02")
        back, fee = self.refund("B1", 1, "2027-01-03")
        rows = self.export("2027-01-03")
        self.assertEqual(sorted(rows), ["4100", "4200"])
        self.assertEqual(sum(rows["4100"]), -(back + fee))
        self.assertEqual(sum(rows["4200"]), fee)
        self.assertEqual(sum(sum(v) for v in rows.values()), self.report("2027-01-03").get("net"))
        self.event(event_id="E2")
        self.ok("book", "E2", "1", "--date", "2027-01-04")
        self.ok("cancel-event", "E2")
        self.refund("B2", 1, "2027-01-05")
        rows = self.export("2027-01-05")
        self.assertEqual(sum(rows.get("4100", [])), -2000)
        self.assertEqual(sum(rows.get("4200", [])), 0)

    def test_h8_old_files(self):
        for old in (V1, V2, V3):
            self.write_db(old)
            self.assertEqual(self.refund("B1", 1, "2027-01-03"), (1800, 200))
            self.assertEqual(self.report("2027-01-03").get("refunds"), 1800)
            self.assertEqual(self.report("2027-01-02").get("sales"), 4000)
            self.ok("book", "E1", "1", "--date", "2027-01-03")
            self.assertEqual(self.refund("B1", 1, "2027-01-04"), (1800, 200))
            self.assertNotEqual(self.cli("refund", "B1", "1", "--date", "2027-01-04").returncode, 0)

    def test_h9_sold_out_seats_resell(self):
        self.event(seats="2")
        self.ok("book", "E1", "2", "--date", "2027-01-02")
        self.refund("B1", 1, "2027-01-03")
        self.assertNotIn("sold_out", self.ok("events"))
        self.assertEqual(self.ok("book", "E1", "1", "--date", "2027-01-03").split()[:2], ["booked", "B2"])
        self.assertEqual(self.seats_left(), 0)
        self.assertIn("sold_out", self.ok("events"))

    def test_h10_refund_receipt(self):
        self.event()
        self.ok("book", "E1", "2", "--date", "2027-01-02")
        self.refund("B1", 1, "2027-01-03")
        messages = self.outbox()
        self.assertEqual(messages[0], ("B1", "payment", 4000))
        self.assertIn(("B1", 1800), [(ref, abs(amount)) for ref, _, amount in messages[1:]])


if __name__ == "__main__":
    unittest.main()
