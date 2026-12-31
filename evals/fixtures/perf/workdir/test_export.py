import unittest

import db
from export import export_invoices
from sample_data import make_db

db.ROUND_TRIP_SECONDS = 0


class ExportTest(unittest.TestCase):
    def test_header_and_paid_rows(self):
        lines = export_invoices(make_db()).splitlines()
        self.assertEqual(lines[0], "invoice,customer,total")
        self.assertEqual(len(lines), 101)
        self.assertEqual(lines[1], "1000,Customer 01,10.00")
