import unittest

import db
from orders import list_orders
from sample_data import make_db

db.ROUND_TRIP_SECONDS = 0


class ListOrdersTest(unittest.TestCase):
    def test_newest_first_with_customer_names(self):
        rows = list_orders(make_db())
        self.assertEqual(len(rows), 900)
        self.assertEqual(rows[0]["id"], 5899)
        self.assertEqual(rows[0]["customer"], "Customer 30")

    def test_filters_by_status(self):
        rows = list_orders(make_db(), status="shipped")
        self.assertEqual(len(rows), 300)
