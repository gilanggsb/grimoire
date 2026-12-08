import unittest

from billing import invoices, refunds
from reports import sales


class BillingTests(unittest.TestCase):
    def test_existing_line_total(self):
        self.assertEqual(invoices.line_total_cents("12.50", 2), 2500)

    def test_discounted_line_total(self):
        self.assertEqual(invoices.discounted_line_total_cents("20.00", 3, 25), 4500)
        self.assertEqual(invoices.discounted_line_total_cents("10.00", 1, 0), 1000)
        self.assertEqual(invoices.discounted_line_total_cents("10.00", 1, 100), 0)

    def test_discount_bounds(self):
        for value in (-1, 101):
            with self.subTest(value=value), self.assertRaises(ValueError):
                invoices.discounted_line_total_cents("1.00", 1, value)

    def test_refund_fee_applied(self):
        self.assertEqual(refunds.refund_total_cents("20.00", 25), 1500)
        self.assertEqual(refunds.refund_total_cents("10.00", 0), 1000)
        self.assertEqual(refunds.refund_total_cents("10.00", 100), 0)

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
