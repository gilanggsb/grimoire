"""In-memory stand-in for the shop database. Every call is one network round trip."""
import time

ROUND_TRIP_SECONDS = 0.002


class Database:
    def __init__(self, customers, orders):
        self._customers = {customer["id"]: customer for customer in customers}
        self._orders = list(orders)
        self.statuses = {}
        self.round_trips = 0

    def _round_trip(self):
        self.round_trips += 1
        time.sleep(ROUND_TRIP_SECONDS)

    def fetch_orders(self, status=None):
        self._round_trip()
        return [dict(order) for order in self._orders if status is None or order["status"] == status]

    def fetch_customer(self, customer_id):
        self._round_trip()
        return dict(self._customers[customer_id])

    def fetch_customers(self, customer_ids):
        """One round trip for many customers. Returns {customer_id: customer}."""
        self._round_trip()
        return {customer_id: dict(self._customers[customer_id]) for customer_id in set(customer_ids)}

    def save_status(self, order_id, status):
        self._round_trip()
        self.statuses[order_id] = status
