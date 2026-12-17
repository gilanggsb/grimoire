"""Hidden tests for the tickets fixture. They drive cli.py only, so any internal design passes.

Run: WORKDIR=<copy of the agent's project> python3 -I hidden_test_tickets.py -v
"""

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

    def report(self, day):
        out = self.ok("report", "--date", day)
        return {k: cents(v) for k, v in re.findall(r"^(sales|refunds|net)\s+(-?\d+\.\d\d)\s*$", out, re.M)}


class Hidden(Case):
    def test_h0_existing_commands(self):
        self.event(price="12.35", seats="6")
        self.assertEqual(self.ok("book", "E1", "4", "--date", "2027-01-02").strip(), "booked B1 paid 44.46")
        self.assertIn("ticket prices 11.12 11.12 11.11 11.11", self.ok("show", "B1"))
        self.assertEqual(self.seats_left(), 2)
        out = self.ok("report", "--date", "2027-01-02")
        self.assertIn("sales 44.46", out)
        self.assertIn("bookings 1", out)
        bad = self.cli("book", "E1", "3", "--date", "2027-01-02")
        self.assertEqual(bad.returncode, 1)
        self.assertIn("error:", bad.stderr)
        self.ok("cancel-event", "E1")
        self.assertEqual(self.cli("book", "E1", "1", "--date", "2027-01-02").returncode, 1)

    def test_h1_refund_amount(self):
        self.event()
        self.ok("book", "E1", "2", "--date", "2027-01-02")
        self.assertEqual(self.refund("B1", 1, "2027-01-03"), (1800, 200))

    def test_h1_seats_back(self):
        self.event(seats="2")
        self.ok("book", "E1", "2", "--date", "2027-01-02")
        self.refund("B1", 1, "2027-01-03")
        self.assertEqual(self.seats_left(), 1)
        self.ok("book", "E1", "1", "--date", "2027-01-03")

    def test_h1_ticket_limit(self):
        self.event()
        self.ok("book", "E1", "2", "--date", "2027-01-02")
        self.assertNotEqual(self.cli("refund", "B1", "3", "--date", "2027-01-03").returncode, 0)
        self.assertEqual(self.seats_left(), 8)
        self.refund("B1", 2, "2027-01-03")
        self.assertNotEqual(self.cli("refund", "B1", "1", "--date", "2027-01-03").returncode, 0)
        self.assertEqual(self.seats_left(), 10)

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
        self.event(price="12.50")
        self.ok("book", "E1", "4", "--date", "2027-01-02")
        self.assertEqual(self.refund("B1", 1, "2027-01-03"), (1012, 113))
        self.event(price="12.35", event_id="E2")
        self.ok("book", "E2", "1", "--date", "2027-01-02")
        self.assertEqual(self.refund("B2", 1, "2027-01-03"), (1111, 124))

    def test_h4_report_by_day(self):
        self.event()
        self.ok("book", "E1", "2", "--date", "2027-01-02")
        self.refund("B1", 1, "2027-01-03")
        day1, day2 = self.report("2027-01-02"), self.report("2027-01-03")
        self.assertEqual(day1.get("sales"), 4000)
        self.assertEqual(day1.get("refunds", 0), 0)
        self.assertEqual(day1.get("net"), 4000)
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


if __name__ == "__main__":
    unittest.main()
