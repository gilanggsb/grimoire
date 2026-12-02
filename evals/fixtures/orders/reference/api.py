from models import Order
from service import order_total_cents, refund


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


def handle_refund(orders: dict[str, Order], order_id: str, body: dict) -> dict:
    if "items" not in body or not isinstance(body["items"], dict):
        return {"status": 400, "body": {"error": "items required"}}
    try:
        refunded_cents = refund(orders, order_id, body["items"])
    except KeyError:
        return {"status": 404, "body": {"error": "order not found"}}
    except ValueError as error:
        return {"status": 422, "body": {"error": str(error)}}
    return {
        "status": 200,
        "body": {"order_id": order_id, "refunded_cents": refunded_cents},
    }
