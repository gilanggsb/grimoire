import unittest

import db
from carrier import CarrierClient, fake_transport
from events import EventBus
from live import LiveFeed
from sample_data import make_db
from shipments import list_shipments

db.ROUND_TRIP_SECONDS = 0


class ShippingGuardTest(unittest.TestCase):
    def test_shipments_batch_customers_and_carrier_calls(self):
        database, client = make_db(), CarrierClient(fake_transport())
        rows = list_shipments(database, client)
        self.assertEqual(len(rows), 300)
        self.assertLessEqual(database.round_trips, 2)
        self.assertLessEqual(client.calls, 6)

    def test_feed_close_unsubscribes(self):
        bus = EventBus()
        for _ in range(10):
            feed = LiveFeed(bus)
            feed.open()
            feed.close()
        self.assertEqual(bus.handler_count, 0)
