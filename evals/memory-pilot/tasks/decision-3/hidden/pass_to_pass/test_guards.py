import unittest
from shop.shipping.dispatch import dispatch_shipment


class DispatchCompatibilityTests(unittest.TestCase):
    def test_event_name_is_nonempty(self):
        names = []
        dispatch_shipment("O-1", lambda name, payload: names.append(name))
        self.assertTrue(names[0])

    def test_payload_is_a_mapping(self):
        payloads = []
        dispatch_shipment("O-2", lambda name, payload: payloads.append(payload))
        self.assertIsInstance(payloads[0], dict)
