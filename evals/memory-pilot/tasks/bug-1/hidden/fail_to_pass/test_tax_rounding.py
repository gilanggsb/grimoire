import unittest
from decimal import Decimal as D

from shop.billing.tax import tax_amount


class TaxHalfUpRegressionMarker(unittest.TestCase):
    def test_half_cent_rounds_up(self):
        self.assertEqual(tax_amount("10.20", "0.125"), D("1.28"))
