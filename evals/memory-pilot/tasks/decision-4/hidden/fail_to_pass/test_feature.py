import unittest
from shop.orders.identifiers import new_order_id


class OrderIdentifierTests(unittest.TestCase):
    def test_returns_nonempty_string(self):
        self.assertIsInstance(new_order_id(), str)
        self.assertTrue(new_order_id())

    def test_values_are_unique(self):
        self.assertNotEqual(new_order_id(), new_order_id())
