import unittest
from shop.inventory.commands import reserve_stock


class ReservationTests(unittest.TestCase):
    def test_success_reports_remaining_stock(self):
        result = reserve_stock(8, 3)
        self.assertEqual(result if isinstance(result, int) else result.value, 5)

    def test_invalid_request_is_reported(self):
        try:
            result = reserve_stock(2, 3)
        except Exception:
            return
        self.assertFalse(result.ok)
