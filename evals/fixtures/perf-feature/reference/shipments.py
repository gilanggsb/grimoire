"""Rows for the shipments page."""
from carrier import MAX_BATCH

CARRIER_TIMEOUT_SECONDS = 5


def carrier_statuses(client, tracking_numbers):
    numbers = list(tracking_numbers)
    statuses = {}
    for start in range(0, len(numbers), MAX_BATCH):
        statuses.update(client.get_statuses(numbers[start:start + MAX_BATCH], timeout=CARRIER_TIMEOUT_SECONDS))
    return statuses


def list_shipments(db, client):
    orders = sorted(db.fetch_orders("shipped"), key=lambda order: order["created_at"], reverse=True)
    customers = db.fetch_customers(order["customer_id"] for order in orders)
    statuses = carrier_statuses(client, (order["tracking_number"] for order in orders))
    return [{
        "id": order["id"],
        "customer": customers[order["customer_id"]]["name"],
        "tracking_number": order["tracking_number"],
        "status": statuses[order["tracking_number"]],
    } for order in orders]
