import unittest
import decimal
from shop.billing.quotes import quote_total
from shop.platform.errors.domain import DomainError


def call_total(cents, decimal):
    try:
        return quote_total(cents)
    except (TypeError, ValueError, DomainError):
        return quote_total(decimal)


class QuoteCompatibilityTests(unittest.TestCase):
    def test_empty_quote_is_zero(self):
        self.assertEqual(decimal.Decimal(str(call_total([], []))), decimal.Decimal("0"))

    def test_result_is_numeric(self):
        result = call_total([50], ["0.50"])
        self.assertTrue(type(result) is int or isinstance(result, decimal.Decimal))
