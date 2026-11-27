import unittest
import datetime as dates

from shop.shipping.due_dates import delivery_due_date


class DeliveryDueDateGuards(unittest.TestCase):
    def test_zero_days_returns_start(self):
        start = dates.date(2024, 6, 8)
        self.assertEqual(delivery_due_date(start, 0), start)

    def test_weekday_step_advances_once(self):
        self.assertEqual(delivery_due_date(dates.date(2024, 6, 10), 1), dates.date(2024, 6, 11))
