"""Rows for the orders page."""
from pricing import discounted


def list_orders(db, status=None):
    """Orders newest first, with the customer name and the discounted total."""
    orders = db.fetch_orders(status)
    customers = db.fetch_customers(order["customer_id"] for order in orders)
    rows = []
    for order in orders:
        customer = customers[order["customer_id"]]
        rows.append({
            "id": order["id"],
            "created_at": order["created_at"],
            "status": order["status"],
            "customer": customer["name"],
            "total": discounted(order["total"], customer["tier"]),
        })
    rows.sort(key=lambda row: row["created_at"], reverse=True)
    return rows
