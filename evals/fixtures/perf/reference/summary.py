"""Customer summaries for the account page and the summary worker."""
from collections import OrderedDict

CACHE_SIZE = 1024
_cache = OrderedDict()


def customer_summary(db, customer_id, since):
    """Order count and revenue for one customer since a point in time."""
    key = (customer_id, since)
    if key in _cache:
        _cache.move_to_end(key)
        return _cache[key]
    orders = db.fetch_orders_for_customer(customer_id, since)
    _cache[key] = {
        "customer_id": customer_id,
        "since": since,
        "order_count": len(orders),
        "revenue": round(sum(order["total"] for order in orders), 2),
        "orders": orders,
    }
    if len(_cache) > CACHE_SIZE:
        _cache.popitem(last=False)
    return _cache[key]
