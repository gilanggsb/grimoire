import unittest
from shop.shipping.dispatch import dispatch_shipment


class DispatchTests(unittest.TestCase):
    def test_notifies_subscriber(self):
        seen = []
        dispatch_shipment("O-7", lambda name, payload: seen.append((name, payload)))
        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0][1]["order_number"], "O-7")

    def test_returns_emitted_payload(self):
        seen = []
        result = dispatch_shipment("O-8", lambda name, payload: seen.append(payload))
        self.assertEqual(result, seen[0])
