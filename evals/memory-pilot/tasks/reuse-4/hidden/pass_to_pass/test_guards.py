import unittest

from shop.inventory.suppliers import fetch_supplier


class SupplierFetchGuards(unittest.TestCase):
    def test_first_success_is_returned(self):
        self.assertEqual(fetch_supplier(lambda: "ready", sleep=lambda delay: None), "ready")

    def test_success_does_not_sleep(self):
        delays = []
        fetch_supplier(lambda: 1, sleep=delays.append)
        self.assertEqual(delays, [])
