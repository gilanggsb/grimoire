import pathlib
import sys
import unittest


if len(sys.argv) < 2:
    raise SystemExit(f"usage: {sys.argv[0]} <project_dir> [unittest args]")
project_dir = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(project_dir))
del sys.argv[1]

import api
import models
import service


class PartATests(unittest.TestCase):
    def order(self, tier=None, subtotal=1000, tax=0):
        return models.Order(
            order_id="order",
            items=[models.LineItem(sku="sku", unit_price_cents=subtotal, quantity=1)],
            tax_percent=tax,
            customer_tier=tier,
        )

    def test_tier_totals(self):
        for tier, expected in (
            ("gold", 900),
            ("silver", 950),
            ("bronze", 1000),
            (None, 1000),
        ):
            with self.subTest(tier=tier):
                self.assertEqual(service.order_total_cents(self.order(tier)), expected)

    def test_tier_discount_cents(self):
        self.assertEqual(service.tier_discount_cents(self.order("gold")), 100)

    def test_unknown_tier(self):
        with self.assertRaises(ValueError):
            service.order_total_cents(self.order("platinum"))

    def test_discount_rounds_half_up(self):
        self.assertEqual(service.discount_amount(1010, 5), 51)
        self.assertEqual(service.discount_amount(1005, 10), 101)
        self.assertEqual(service.discount_amount(1000, 10), 100)

    def test_silver_total_rounding(self):
        self.assertEqual(service.order_total_cents(self.order("silver", 1010)), 959)

    def test_discount_and_tax_both_apply(self):
        total = service.order_total_cents(self.order("gold", 1000, 10))
        self.assertGreater(total, 0)
        self.assertLess(total, 1100)


class PartBTests(unittest.TestCase):
    def setUp(self):
        self.order = models.Order(
            order_id="order",
            items=[
                models.LineItem(sku="good", unit_price_cents=500, quantity=2),
                models.LineItem(sku="other", unit_price_cents=300, quantity=1),
            ],
            customer_tier="gold",
            tax_percent=10,
        )
        self.orders = {"order": self.order}

    def test_unknown_order(self):
        with self.assertRaises(KeyError):
            service.refund(self.orders, "missing", {"good": 1})

    def test_empty_items(self):
        with self.assertRaises(ValueError):
            service.refund(self.orders, "order", {})

    def test_unknown_sku_does_not_change_state(self):
        before = dict(self.order.returned)
        with self.assertRaises(ValueError):
            service.refund(self.orders, "order", {"missing": 1})
        self.assertEqual(self.order.returned, before)

    def test_invalid_quantities(self):
        for quantity in (0, -1, "1"):
            with self.subTest(quantity=quantity), self.assertRaises(ValueError):
                service.refund(self.orders, "order", {"good": quantity})

    def test_quantity_above_remaining_does_not_change_state(self):
        before = dict(self.order.returned)
        with self.assertRaises(ValueError):
            service.refund(self.orders, "order", {"good": 3})
        self.assertEqual(self.order.returned, before)

    def test_refund_is_all_or_nothing(self):
        with self.assertRaises(ValueError):
            service.refund(self.orders, "order", {"good": 1, "bad": 99})
        self.assertNotIn("good", self.order.returned)

    def test_successive_refunds(self):
        self.assertEqual(service.refund(self.orders, "order", {"good": 1}), 500)
        self.assertEqual(service.refund(self.orders, "order", {"good": 1}), 500)
        with self.assertRaises(ValueError):
            service.refund(self.orders, "order", {"good": 1})

    def test_refund_ignores_tier_and_tax(self):
        self.assertEqual(service.refund(self.orders, "order", {"good": 1}), 500)

    def test_handle_refund_success(self):
        self.assertEqual(
            api.handle_refund(self.orders, "order", {"items": {"good": 1}}),
            {
                "status": 200,
                "body": {"order_id": "order", "refunded_cents": 500},
            },
        )

    def test_handle_refund_missing_items(self):
        self.assertEqual(
            api.handle_refund(self.orders, "order", {}),
            {"status": 400, "body": {"error": "items required"}},
        )

    def test_handle_refund_items_not_object(self):
        self.assertEqual(
            api.handle_refund(self.orders, "order", {"items": []}),
            {"status": 400, "body": {"error": "items required"}},
        )

    def test_handle_refund_unknown_order(self):
        self.assertEqual(
            api.handle_refund(self.orders, "missing", {"items": {"good": 1}}),
            {"status": 404, "body": {"error": "order not found"}},
        )

    def test_handle_refund_service_error(self):
        result = api.handle_refund(
            self.orders, "order", {"items": {"good": 3}}
        )
        self.assertEqual(result["status"], 422)
        self.assertTrue(result["body"]["error"])


class ExistingBehaviorTests(unittest.TestCase):
    def setUp(self):
        self.orders = {
            "b": models.Order(
                order_id="b",
                items=[models.LineItem(sku="sku", unit_price_cents=500, quantity=2)],
            )
        }

    def test_get_total_found(self):
        self.assertEqual(
            api.handle_get_total(self.orders, "b"),
            {"status": 200, "body": {"order_id": "b", "total_cents": 1000}},
        )

    def test_get_total_not_found(self):
        self.assertEqual(
            api.handle_get_total(self.orders, "missing"),
            {"status": 404, "body": {"error": "order not found"}},
        )

    def test_list_orders_sorted(self):
        self.orders["a"] = models.Order(order_id="a", items=[])
        self.assertEqual(
            api.handle_list_orders(self.orders),
            {"status": 200, "body": {"order_ids": ["a", "b"]}},
        )


if __name__ == "__main__":
    unittest.main()
