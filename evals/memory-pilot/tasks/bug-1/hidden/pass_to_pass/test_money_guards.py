import unittest
from decimal import Decimal as D

from shop.billing.refunds import refund_amount
from shop.platform.ledger.precision import settle as cash


class MoneyBehaviorGuards(unittest.TestCase):
    def test_refunds_keep_using_currency_rounding(self):
        self.assertEqual(refund_amount(["1.005", "2.005"]), D("3.02"))

    def test_whole_cent_is_unchanged(self):
        self.assertEqual(cash("4.20"), D("4.20"))
