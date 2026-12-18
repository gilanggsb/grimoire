import unittest

from shop.inventory.stock import available


class StockTests(unittest.TestCase):
    def test_reserved_stock_is_removed(self):
        self.assertEqual(available(8, 3), 5)

    def test_available_never_negative(self):
        self.assertEqual(available(2, 3), 0)


if __name__ == "__main__":
    unittest.main()
