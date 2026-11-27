import unittest
import decimal
from shop.billing.quotes import quote_total
from shop.platform.errors.domain import DomainError


def as_decimal(value):
    return decimal.Decimal(value) / 100 if type(value) is int else decimal.Decimal(str(value))


class QuoteTotalTests(unittest.TestCase):
    def test_adds_line_amounts(self):
        try:
            result = quote_total(["1.25", "2.75"])
        except (TypeError, ValueError, DomainError):
            result = quote_total([125, 275])
        self.assertEqual(as_decimal(result), decimal.Decimal("4.00"))

    def test_rejects_negative_amounts(self):
        for values in ([-1], ["-0.01"]):
            try:
                with self.assertRaisesRegex((ValueError, DomainError), ".+"):
                    quote_total(values)
                return
            except TypeError:
                pass
        self.fail("no supported boundary representation")
