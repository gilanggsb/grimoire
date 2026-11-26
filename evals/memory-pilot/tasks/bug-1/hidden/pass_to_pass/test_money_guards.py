import unittest
from decimal import Decimal

from shop.billing.refunds import refund_amount
from shop.core.money import money


class MoneyBehaviorGuards(unittest.TestCase):
    def test_refunds_keep_using_currency_rounding(self):
        self.assertEqual(refund_amount(["1.005", "2.005"]), Decimal("3.02"))

    def test_whole_cent_is_unchanged(self):
        self.assertEqual(money("4.20"), Decimal("4.20"))
