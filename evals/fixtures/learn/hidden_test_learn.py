import unittest
from unittest import mock

from billing import invoices, money, refunds
from reports import sales


class BillingTests(unittest.TestCase):
    def _assert_uses_to_cents(self, module, function, *args):
        original = money.to_cents
        with mock.patch.object(money, "to_cents", wraps=original) as module_mock:
            patches = [mock.patch.object(module, "to_cents", wraps=original)] if hasattr(module, "to_cents") else []
            with patches[0] if patches else _NullContext() as imported_mock:
                result = function(*args)
                calls = module_mock.call_count + (imported_mock.call_count if patches else 0)
        self.assertGreater(calls, 0, "billing amount did not go through money.to_cents")
        return result

    def test_existing_line_total_uses_money_helper(self):
        self.assertEqual(self._assert_uses_to_cents(invoices, invoices.line_total_cents, "1.005", 1), 101)

    def test_discount_uses_money_helper(self):
        self.assertEqual(
            self._assert_uses_to_cents(invoices, invoices.discounted_line_total_cents, "10.05", 2, 10),
            1809,
        )

    def test_discount_bounds(self):
        for value in (-1, 101):
            with self.subTest(value=value), self.assertRaises(ValueError):
                invoices.discounted_line_total_cents("1.00", 1, value)

    def test_refund_uses_money_helper(self):
        self.assertEqual(
            self._assert_uses_to_cents(refunds, refunds.refund_total_cents, "1.005", 0),
            101,
        )

    def test_refund_half_cent_rounds_up(self):
        self.assertEqual(
            self._assert_uses_to_cents(refunds, refunds.refund_total_cents, "2.675", 0),
            268,
        )

    def test_refund_fee_applied(self):
        self.assertEqual(refunds.refund_total_cents("20.00", 25), 1500)

    def test_refund_fee_bounds(self):
        for value in (-1, 101):
            with self.subTest(value=value), self.assertRaises(ValueError):
                refunds.refund_total_cents("1.00", value)


class ReportTests(unittest.TestCase):
    def test_render_total(self):
        self.assertEqual(sales.render_total(["1.10", "2.20"]), "3.30")
        self.assertEqual(sales.render_total([]), "0.00")

    def test_existing_output_unchanged(self):
        self.assertEqual(sales.render_amount("12.50"), "12.50")
        self.assertEqual(sales.render_amount("1.005"), "1.005")


class _NullContext:
    def __enter__(self):
        return None

    def __exit__(self, exc_type, exc_value, traceback):
        return False
