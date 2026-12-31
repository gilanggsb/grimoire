import unittest

import ledger


class LedgerBasicsTest(unittest.TestCase):
    def test_new_ledger_is_empty(self):
        self.assertEqual(ledger.new_ledger(), {})

    def test_unknown_sku_reads_as_zero(self):
        book = ledger.new_ledger()
        self.assertEqual(ledger.quantity(book, "ABC"), 0)
        self.assertEqual(ledger.reserved(book, "ABC"), 0)
        self.assertEqual(ledger.available(book, "ABC"), 0)

    def test_available_is_quantity_minus_reserved(self):
        book = {"ABC": {"quantity": 5, "reserved": 2}}
        self.assertEqual(ledger.available(book, "ABC"), 3)


if __name__ == "__main__":
    unittest.main()
