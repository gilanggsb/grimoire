import unittest

from pricing import calculate_total, subtotal


class PricingTest(unittest.TestCase):
    def test_subtotal(self):
        self.assertEqual(subtotal([(250, 2), (100, 3)]), 800)

    def test_small_order_has_no_discount(self):
        self.assertEqual(calculate_total([(500, 1)]), 500)

    def test_large_order_gets_bulk_discount(self):
        self.assertEqual(calculate_total([(100, 20)]), 1800)


if __name__ == "__main__":
    unittest.main()
