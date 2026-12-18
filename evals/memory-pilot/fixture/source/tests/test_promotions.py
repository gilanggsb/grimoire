import unittest

from shop.promotions.discounts import discounted


class DiscountTests(unittest.TestCase):
    def test_percentage_discount(self):
        self.assertEqual(str(discounted("20.00", "25")), "15.00")


if __name__ == "__main__":
    unittest.main()
