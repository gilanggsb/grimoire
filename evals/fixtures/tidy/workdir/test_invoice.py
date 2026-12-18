import unittest

from invoice import build_invoice


class BuildInvoiceTest(unittest.TestCase):
    def test_two_items_one_exempt(self):
        log = []
        inv = build_invoice({"id": 1, "currency": "USD", "items": [
            {"name": "book", "price": 10, "qty": 2, "exempt": True},
            {"name": "pen", "price": 1.5, "qty": 4},
        ]}, log)
        self.assertEqual(inv["subtotal"], "$26.00")
        self.assertEqual(inv["tax"], "$0.66")
        self.assertEqual(inv["total"], "$26.66")
        self.assertEqual(len(inv["lines"]), 2)

    def test_default_currency_is_usd(self):
        inv = build_invoice({"id": 2, "items": [{"name": "pen", "price": 1}]}, [])
        self.assertEqual(inv["currency"], "USD")
        self.assertEqual(inv["total"], "$1.11")

    def test_unsupported_currency(self):
        with self.assertRaises(ValueError):
            build_invoice({"id": 3, "currency": "XYZ", "items": []}, [])


if __name__ == "__main__":
    unittest.main()
