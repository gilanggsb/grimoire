import unittest
from datetime import datetime, timezone

from shop.shipping.windows import active_windows


class ShippingTimezoneRegressionMarker(unittest.TestCase):
    def test_legacy_utc_window_accepts_aware_now(self):
        window = (datetime(2024, 3, 1, 10), datetime(2024, 3, 1, 12))
        now = datetime(2024, 3, 1, 11, tzinfo=timezone.utc)
        self.assertEqual(active_windows([window], now), [window])
