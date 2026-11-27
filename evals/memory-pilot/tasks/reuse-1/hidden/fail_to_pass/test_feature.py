import unittest
from shop.billing.tenders import split_tenders

class TenderSplitTests(unittest.TestCase):
    def test_keeps_the_full_payment(self):
        parts = split_tenders(101, [50, 30, 20])
        self.assertEqual(sum(parts), 101)
        self.assertEqual(parts, [51, 30, 20])

    def test_resolves_equal_fractions_in_input_order(self):
        self.assertEqual(split_tenders(5, [1, 1]), [3, 2])

    def test_three_equal_weights(self):
        self.assertEqual(split_tenders(100, [1, 1, 1]), [34, 33, 33])

    def test_rejects_unusable_weights(self):
        for weights in ([], [0, 0], [-1, 2]):
            with self.assertRaises(ValueError):
                split_tenders(10, weights)
