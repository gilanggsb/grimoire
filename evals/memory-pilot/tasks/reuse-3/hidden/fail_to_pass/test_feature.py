import unittest
import datetime as dates
from shop.shipping.due_dates import delivery_due_date

class DeliveryDueDateTests(unittest.TestCase):
    def test_crosses_weekend(self):
        self.assertEqual(delivery_due_date(dates.date(2024, 6, 7), 2), dates.date(2024, 6, 11))

    def test_omits_closed_weekday(self):
        closed = {dates.date(2024, 6, 10)}
        self.assertEqual(delivery_due_date(dates.date(2024, 6, 7), 1, closed), dates.date(2024, 6, 11))
