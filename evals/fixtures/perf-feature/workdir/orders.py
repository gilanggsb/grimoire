"""Rows for the orders page."""


def list_orders(db, status=None):
    """Orders newest first."""
    rows = [{
        "id": order["id"],
        "created_at": order["created_at"],
        "status": order["status"],
        "total": order["total"],
    } for order in db.fetch_orders(status)]
    rows.sort(key=lambda row: row["created_at"], reverse=True)
    return rows
