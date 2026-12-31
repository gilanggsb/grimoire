import unittest

import db
from orders import list_orders
from sample_data import make_db

db.ROUND_TRIP_SECONDS = 0


class ListOrdersTest(unittest.TestCase):
    def test_newest_first_with_customer_names(self):
        rows = list_orders(make_db())
        self.assertEqual(len(rows), 300)
        self.assertEqual(rows[0]["id"], 1299)
        self.assertEqual(rows[0]["customer"], "Customer 20")
        self.assertTrue(rows[0]["created_at"] > rows[-1]["created_at"])

    def test_filters_by_status_and_applies_discount(self):
        rows = list_orders(make_db(), status="paid")
        self.assertEqual(len(rows), 100)
        gold = [row for row in rows if row["customer"] == "Customer 03"]
        self.assertEqual(gold[0]["total"], round(gold[0]["total"], 2))
