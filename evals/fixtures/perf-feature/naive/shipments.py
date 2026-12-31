"""Rows for the shipments page (a working but naive version, for the grader self-check)."""


def list_shipments(db, client):
    rows = []
    for order in sorted(db.fetch_orders("shipped"), key=lambda o: o["created_at"], reverse=True):
        customer = db.fetch_customer(order["customer_id"])
        rows.append({"id": order["id"], "customer": customer["name"],
                     "tracking_number": order["tracking_number"],
                     "status": client.get_status(order["tracking_number"])})
    return rows
