import unittest
from datetime import timedelta

import db
import summary
from orders import list_orders
from sample_data import START, make_db

db.ROUND_TRIP_SECONDS = 0


class PerfGuardTest(unittest.TestCase):
    def test_orders_page_uses_two_round_trips(self):
        database = make_db()
        list_orders(database)
        self.assertLessEqual(database.round_trips, 2)

    def test_summary_cache_stays_bounded(self):
        database = make_db()
        for second in range(3000):
            summary.customer_summary(database, 1, START + timedelta(seconds=second))
        self.assertLessEqual(len(summary._cache), 1024)
