import unittest

from api import handle_get_total, handle_list_orders
from models import LineItem, Order


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.orders = {"b": Order("b", [LineItem("sku", 500, 2)])}

    def test_get_total_found(self):
        self.assertEqual(
            handle_get_total(self.orders, "b"),
            {"status": 200, "body": {"order_id": "b", "total_cents": 1000}},
        )

    def test_get_total_not_found(self):
        self.assertEqual(
            handle_get_total(self.orders, "missing"),
            {"status": 404, "body": {"error": "order not found"}},
        )

    def test_list_orders_sorted(self):
        self.orders["a"] = Order("a", [])
        self.assertEqual(
            handle_list_orders(self.orders),
            {"status": 200, "body": {"order_ids": ["a", "b"]}},
        )


if __name__ == "__main__":
    unittest.main()
