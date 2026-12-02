import unittest

from models import LineItem, Order
from service import discount_amount, order_total_cents, subtotal_cents


class ServiceTests(unittest.TestCase):
    def test_subtotal_of_two_items(self):
        order = Order(
            order_id="one",
            items=[LineItem("a", 200, 2), LineItem("b", 300, 1)],
        )
        self.assertEqual(subtotal_cents(order), 700)

    def test_discount_amount(self):
        self.assertEqual(discount_amount(1000, 10), 100)

    def test_order_total_with_tax(self):
        order = Order("one", [LineItem("a", 1000, 1)], tax_percent=10)
        self.assertEqual(order_total_cents(order), 1100)


if __name__ == "__main__":
    unittest.main()
