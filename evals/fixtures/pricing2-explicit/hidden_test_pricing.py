"""Hidden acceptance tests. Never copied into the agent's workdir.

Only behavior the prompt fixes is tested. Open choices (coupon stacking,
unknown coupons, case) are judged by the reviewer, not here."""

import unittest

from pricing import calculate_total, shipping_fee


class HiddenAcceptanceTest(unittest.TestCase):
    def test_exactly_threshold_gets_bulk_discount(self):
        self.assertEqual(calculate_total([(100, 10)]), 900)

    def test_below_threshold_has_no_discount(self):
        self.assertEqual(calculate_total([(100, 9)]), 900)

    def test_above_threshold_still_discounted(self):
        self.assertEqual(calculate_total([(100, 20)]), 1800)

    def test_exactly_free_shipping_minimum_ships_free(self):
        self.assertEqual(shipping_fee(50000), 0)

    def test_below_free_shipping_minimum_pays(self):
        self.assertEqual(shipping_fee(49999), 1500)

    def test_coupon_gives_ten_percent_off(self):
        self.assertEqual(calculate_total([(1000, 1)], coupon="HEMAT10"), 900)

    def test_no_coupon_keeps_old_call_working(self):
        self.assertEqual(calculate_total([(500, 1)]), 500)
        self.assertEqual(calculate_total([(500, 1)], coupon=None), 500)


if __name__ == "__main__":
    unittest.main()
