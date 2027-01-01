import unittest
from datetime import timedelta

import db
from sample_data import START, make_db
from summary import customer_summary
from worker import run_once

db.ROUND_TRIP_SECONDS = 0


class SummaryTest(unittest.TestCase):
    def test_counts_orders_since(self):
        result = customer_summary(make_db(), 1, START)
        self.assertEqual(result["order_count"], 15)
        later = customer_summary(make_db(), 1, START + timedelta(days=30))
        self.assertLess(later["order_count"], 15)

    def test_worker_returns_one_summary_per_customer(self):
        results = run_once(make_db(), [1, 2, 3], now=START + timedelta(days=40))
        self.assertEqual([r["customer_id"] for r in results], [1, 2, 3])
