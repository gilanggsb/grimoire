import unittest
from decimal import Decimal

from shop.billing.tax import tax_amount


class TaxHalfUpRegressionMarker(unittest.TestCase):
    def test_half_cent_rounds_up(self):
        self.assertEqual(tax_amount("10.20", "0.125"), Decimal("1.28"))
