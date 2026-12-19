import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "db.json")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "cli.py"), "--db", self.db, *args],
                              capture_output=True, text=True)

    def test_book_and_report(self):
        self.assertEqual(self.run_cli("add-event", "E1", "--date", "2027-01-10",
                                      "--price", "12.35", "--seats", "50").returncode, 0)
        out = self.run_cli("book", "E1", "4", "--date", "2027-01-02").stdout
        self.assertEqual(out.strip(), "booked B1 paid 44.46")
        out = self.run_cli("report", "--date", "2027-01-02").stdout
        self.assertIn("sales 44.46", out)
        self.assertIn("seats_left 46", self.run_cli("events").stdout)
        out = self.run_cli("export", "--date", "2027-01-02").stdout.splitlines()
        self.assertEqual(out, ["date,account,amount,ref", "2027-01-02,4000,44.46,B1"])
        self.assertIn("ticket prices 11.12 11.12 11.11 11.11", self.run_cli("show", "B1").stdout)
        self.assertEqual(self.run_cli("outbox").stdout.splitlines(), ["B1 payment 44.46"])

    def test_error_changes_nothing(self):
        self.run_cli("add-event", "E1", "--date", "2027-01-10", "--price", "5", "--seats", "1")
        result = self.run_cli("book", "E1", "2", "--date", "2027-01-02")
        self.assertEqual(result.returncode, 1)
        self.assertIn("error:", result.stderr)
        self.assertIn("seats_left 1", self.run_cli("events").stdout)
