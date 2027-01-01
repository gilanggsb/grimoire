"""Scheduled job that refreshes carrier statuses."""
import time

from carrier import MAX_BATCH, CarrierUnavailable
from shipments import CARRIER_TIMEOUT_SECONDS

MAX_ATTEMPTS = 3
BACKOFF_SECONDS = 0.5


def _fetch_batch(client, numbers):
    for attempt in range(MAX_ATTEMPTS):
        try:
            return client.get_statuses(numbers, timeout=CARRIER_TIMEOUT_SECONDS)
        except CarrierUnavailable:
            if attempt == MAX_ATTEMPTS - 1:
                raise
            time.sleep(BACKOFF_SECONDS * 2 ** attempt)


def refresh_statuses(db, client):
    """Save the carrier status of every shipped order. Returns the ids that failed."""
    orders = db.fetch_orders("shipped")
    failed = []
    for start in range(0, len(orders), MAX_BATCH):
        batch = orders[start:start + MAX_BATCH]
        try:
            statuses = _fetch_batch(client, [order["tracking_number"] for order in batch])
        except CarrierUnavailable:
            failed += [order["id"] for order in batch]
            continue
        for order in batch:
            db.save_status(order["id"], statuses[order["tracking_number"]])
    return failed
