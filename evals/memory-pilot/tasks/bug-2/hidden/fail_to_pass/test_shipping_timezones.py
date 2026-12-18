import unittest
from datetime import datetime, timedelta, timezone

from shop.shipping.windows import active_windows


class ShippingTimezoneRegressionMarker(unittest.TestCase):
    def test_legacy_utc_window_accepts_aware_now(self):
        window = (datetime(2024, 3, 1, 10), datetime(2024, 3, 1, 12))
        now = datetime(2024, 3, 1, 11, tzinfo=timezone.utc)
        self.assertEqual(active_windows([window], now), [window])

    def test_offset_now_is_compared_by_moment(self):
        window = (datetime(2024, 3, 1, 3), datetime(2024, 3, 1, 5))
        now = datetime(2024, 3, 1, 11, tzinfo=timezone(timedelta(hours=7)))
        self.assertEqual(active_windows([window], now), [window])

    def test_offset_window_bounds_are_compared_by_moment(self):
        zone = timezone(timedelta(hours=2))
        window = (datetime(2024, 3, 1, 12, tzinfo=zone), datetime(2024, 3, 1, 14, tzinfo=zone))
        self.assertEqual(active_windows([window], datetime(2024, 3, 1, 10)), [window])
        self.assertEqual(active_windows([window], datetime(2024, 3, 1, 12)), [])
