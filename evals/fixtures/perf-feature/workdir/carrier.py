"""Client for the shipping carrier's HTTP API.

`timeout` is in seconds. With timeout=None a call waits until the carrier answers,
which during a carrier outage can be forever. The carrier raises CarrierUnavailable
when it is down or overloaded.
"""

MAX_BATCH = 50


class CarrierUnavailable(Exception):
    pass


class CarrierClient:
    def __init__(self, transport):
        self._transport = transport
        self.calls = 0

    def get_status(self, tracking_number, timeout=None):
        """Current status of one shipment, such as "in_transit" or "delivered"."""
        self.calls += 1
        return self._transport([tracking_number], timeout)[tracking_number]

    def get_statuses(self, tracking_numbers, timeout=None):
        """Statuses of up to MAX_BATCH shipments in one request. Returns {tracking_number: status}."""
        numbers = list(tracking_numbers)
        if len(numbers) > MAX_BATCH:
            raise ValueError(f"at most {MAX_BATCH} tracking numbers per request")
        self.calls += 1
        return self._transport(numbers, timeout)


def fake_transport(statuses=None):
    """Local stand-in for the carrier API: every shipment is in transit unless listed."""
    statuses = statuses or {}

    def transport(numbers, timeout):
        return {number: statuses.get(number, "in_transit") for number in numbers}

    return transport
