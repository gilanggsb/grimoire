import unittest

from billing.invoices import line_total_cents


class InvoiceTests(unittest.TestCase):
    def test_line_total(self):
        self.assertEqual(line_total_cents("12.50", 2), 2500)


if __name__ == "__main__":
    unittest.main()
