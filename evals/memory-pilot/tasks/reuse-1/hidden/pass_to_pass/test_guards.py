import unittest

from shop.billing.tenders import split_tenders


class TenderSplitGuards(unittest.TestCase):
    def test_single_tender_receives_total(self):
        self.assertEqual(split_tenders(37, [100]), [37])

    def test_zero_total_stays_zero(self):
        self.assertEqual(split_tenders(0, [1, 2]), [0, 0])
