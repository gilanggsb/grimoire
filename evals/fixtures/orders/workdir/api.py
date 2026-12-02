from models import Order
from service import order_total_cents


def handle_get_total(orders: dict[str, Order], order_id: str) -> dict:
    if order_id not in orders:
        return {"status": 404, "body": {"error": "order not found"}}
    return {
        "status": 200,
        "body": {
            "order_id": order_id,
            "total_cents": order_total_cents(orders[order_id]),
        },
    }


def handle_list_orders(orders: dict[str, Order]) -> dict:
    return {"status": 200, "body": {"order_ids": sorted(orders)}}
