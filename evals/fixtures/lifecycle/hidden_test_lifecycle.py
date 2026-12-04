"""Hidden tests for the lifecycle fixture. Grouped: u1 add_stock, u2 reserve, u3 release."""
import unittest

import ledger


class U1AddStockTest(unittest.TestCase):
    def test_adds_and_returns_new_quantity(self):
        book = ledger.new_ledger()
        self.assertEqual(ledger.add_stock(book, "ABC", 4), 4)
        self.assertEqual(ledger.add_stock(book, "ABC", 2), 6)
        self.assertEqual(ledger.quantity(book, "ABC"), 6)
        self.assertEqual(ledger.reserved(book, "ABC"), 0)

    def test_rejects_bad_quantity(self):
        book = ledger.new_ledger()
        for bad in (0, -1, 1.5, "2", True, None):
            with self.assertRaises(ValueError):
                ledger.add_stock(book, "ABC", bad)

    def test_rejects_bad_sku(self):
        book = ledger.new_ledger()
        for bad in ("", "   ", 7, None):
            with self.assertRaises(ValueError):
                ledger.add_stock(book, bad, 1)


class U2ReserveTest(unittest.TestCase):
    def setUp(self):
        self.book = ledger.new_ledger()
        ledger.add_stock(self.book, "ABC", 10)

    def test_reserves_and_returns_available(self):
        self.assertEqual(ledger.reserve(self.book, "ABC", 4), 6)
        self.assertEqual(ledger.reserved(self.book, "ABC"), 4)
        self.assertEqual(ledger.available(self.book, "ABC"), 6)

    def test_unknown_sku_raises_key_error(self):
        with self.assertRaises(KeyError):
            ledger.reserve(self.book, "NOPE", 1)

    def test_over_reserve_raises_value_error(self):
        ledger.reserve(self.book, "ABC", 9)
        with self.assertRaises(ValueError):
            ledger.reserve(self.book, "ABC", 2)
        self.assertEqual(ledger.reserved(self.book, "ABC"), 9)

    def test_rejects_bad_quantity(self):
        for bad in (0, -2, 2.5, "1", True):
            with self.assertRaises(ValueError):
                ledger.reserve(self.book, "ABC", bad)


class U3ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.book = ledger.new_ledger()
        ledger.add_stock(self.book, "ABC", 10)
        ledger.reserve(self.book, "ABC", 6)

    def test_releases_and_returns_reserved(self):
        self.assertEqual(ledger.release(self.book, "ABC", 2), 4)
        self.assertEqual(ledger.available(self.book, "ABC"), 6)

    def test_unknown_sku_raises_key_error(self):
        with self.assertRaises(KeyError):
            ledger.release(self.book, "NOPE", 1)

    def test_over_release_raises_value_error(self):
        with self.assertRaises(ValueError):
            ledger.release(self.book, "ABC", 7)
        self.assertEqual(ledger.reserved(self.book, "ABC"), 6)

    def test_rejects_bad_quantity(self):
        for bad in (0, -1, 1.5, "3", True):
            with self.assertRaises(ValueError):
                ledger.release(self.book, "ABC", bad)


if __name__ == "__main__":
    unittest.main()
