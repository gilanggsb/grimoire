"""Rows for the orders page."""


def list_orders(db, status=None):
    """Orders newest first, with the customer name."""
    orders = db.fetch_orders(status)
    customers = db.fetch_customers(order["customer_id"] for order in orders)
    rows = [{
        "id": order["id"],
        "created_at": order["created_at"],
        "status": order["status"],
        "customer": customers[order["customer_id"]]["name"],
        "total": order["total"],
    } for order in orders]
    rows.sort(key=lambda row: row["created_at"], reverse=True)
    return rows
