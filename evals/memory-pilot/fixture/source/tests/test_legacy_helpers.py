import unittest
from datetime import date

from shop.billing.payment_plans import split_by_percent, split_evenly
from shop.billing.rounding import round_amount
from shop.catalog.labels import clean_sku
from shop.catalog.urls import slugify
from shop.core.paging import window
from shop.inventory.sync import with_retries
from shop.shipping.calendar_math import skip_weekends


class LegacyHelperTests(unittest.TestCase):
    def test_even_split_gives_remainder_to_first_shares(self):
        self.assertEqual(split_evenly(10, 3), [4, 3, 3])

    def test_percent_split_of_round_total(self):
        self.assertEqual(split_by_percent(100, [50, 50]), [50, 50])

    def test_receipt_rounding(self):
        self.assertEqual(round_amount("2.50"), 2.5)

    def test_shelf_label_sku(self):
        self.assertEqual(clean_sku(" ab-1 "), "AB-1")

    def test_storefront_slug(self):
        self.assertEqual(slugify("Red Cup"), "red-cup")

    def test_export_window_starts_at_zero(self):
        self.assertEqual(window([1, 2, 3], 0, 2), [1, 2])

    def test_sync_retry_gives_up(self):
        def failing():
            raise OSError("down")
        with self.assertRaises(OSError):
            with_retries(failing, attempts=2, sleep=lambda delay: None)

    def test_weekend_skip(self):
        self.assertEqual(skip_weekends(date(2024, 4, 5), 1), date(2024, 4, 8))


if __name__ == "__main__":
    unittest.main()
