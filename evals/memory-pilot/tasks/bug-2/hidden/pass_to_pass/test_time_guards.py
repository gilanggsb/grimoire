import unittest
from datetime import datetime, timezone

from shop.promotions.coupons import coupon_is_active
from shop.shipping.windows import active_windows


class TimeBehaviorGuards(unittest.TestCase):
    def test_coupon_handles_mixed_timestamps(self):
        self.assertTrue(coupon_is_active(datetime(2024, 1, 1), datetime(2024, 1, 3), datetime(2024, 1, 2, tzinfo=timezone.utc)))

    def test_window_end_is_exclusive(self):
        end = datetime(2024, 1, 2, tzinfo=timezone.utc)
        self.assertEqual(active_windows([(datetime(2024, 1, 1, tzinfo=timezone.utc), end)], end), [])

    def test_window_start_is_inclusive(self):
        start = datetime(2024, 1, 1, tzinfo=timezone.utc)
        window = (start, datetime(2024, 1, 2, tzinfo=timezone.utc))
        self.assertEqual(active_windows([window], start), [window])
