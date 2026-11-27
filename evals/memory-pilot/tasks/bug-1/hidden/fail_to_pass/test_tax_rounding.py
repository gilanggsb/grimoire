import unittest
from decimal import Decimal as D

from shop.billing.tax import tax_amount


def amount(*args):
    return D(str(tax_amount(*args)))


class TaxHalfUpRegressionMarker(unittest.TestCase):
    def test_half_cent_rounds_up(self):
        self.assertEqual(amount("10.20", "0.125"), D("1.28"))

    def test_float_inputs_carry_no_binary_error(self):
        self.assertEqual(amount(10.2, 0.125), D("1.28"))

    def test_ties_follow_half_up_not_half_even(self):
        self.assertEqual(amount("10.60", "0.125"), D("1.33"))

    def test_credits_mirror_charges(self):
        self.assertEqual(amount("-10.20", "0.125"), D("-1.28"))
