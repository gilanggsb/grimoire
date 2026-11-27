import unittest
from shop.inventory.suppliers import fetch_supplier

class SupplierFetchTests(unittest.TestCase):
    def test_retries_until_available(self):
        calls = []
        def request():
            calls.append(1)
            if len(calls) < 3:
                raise OSError("offline")
            return {"stock": 8}
        delays = []
        self.assertEqual(fetch_supplier(request, sleep=delays.append), {"stock": 8})
        self.assertEqual(delays, [0.1, 0.2])

    def test_raises_last_failure(self):
        with self.assertRaisesRegex(OSError, "closed"):
            fetch_supplier(lambda: (_ for _ in ()).throw(OSError("closed")), attempts=1, sleep=lambda _: None)
