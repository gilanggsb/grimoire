"""Customer summaries for the account page and the summary worker."""

_cache = {}


def customer_summary(db, customer_id, since):
    """Order count and revenue for one customer since a point in time."""
    key = (customer_id, since)
    if key not in _cache:
        orders = db.fetch_orders_for_customer(customer_id, since)
        _cache[key] = {
            "customer_id": customer_id,
            "since": since,
            "order_count": len(orders),
            "revenue": round(sum(order["total"] for order in orders), 2),
            "orders": orders,
        }
    return _cache[key]
