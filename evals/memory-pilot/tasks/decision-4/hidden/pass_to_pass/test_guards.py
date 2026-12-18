import unittest
from shop.orders.identifiers import new_order_id


class OrderIdentifierCompatibilityTests(unittest.TestCase):
    def test_identifier_has_no_whitespace(self):
        self.assertFalse(any(char.isspace() for char in new_order_id()))

    def test_identifier_is_stable_as_text(self):
        value = new_order_id()
        self.assertEqual(str(value), value)
