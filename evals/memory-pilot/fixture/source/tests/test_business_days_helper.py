import unittest
from datetime import date

from shop.platform.calendar.scheduling import business_days


class BusinessDayHelperTests(unittest.TestCase):
    def test_skips_a_weekend(self):
        self.assertEqual(business_days.add_business_days(date(2024, 4, 5), 1), date(2024, 4, 8))

    def test_skips_a_closed_date(self):
        closed = {date(2024, 4, 8)}
        self.assertEqual(business_days.add_business_days(date(2024, 4, 5), 1, closed), date(2024, 4, 9))
