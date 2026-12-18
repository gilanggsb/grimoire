import unittest

from shop.orders.totals import order_total


class OrderTotalTests(unittest.TestCase):
    def test_adds_line_items(self):
        self.assertEqual(str(order_total([("2.00", 2), ("1.25", 1)])), "5.25")


if __name__ == "__main__":
    unittest.main()
