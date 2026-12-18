import unittest
from shop.inventory.commands import reserve_stock


class ReservationCompatibilityTests(unittest.TestCase):
    def test_zero_request_succeeds(self):
        result = reserve_stock(4, 0)
        self.assertEqual(result if isinstance(result, int) else result.value, 4)

    def test_exact_request_leaves_zero(self):
        result = reserve_stock(4, 4)
        self.assertEqual(result if isinstance(result, int) else result.value, 0)
