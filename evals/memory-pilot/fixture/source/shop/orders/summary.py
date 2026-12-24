from shop.platform.ledger.precision import settle


def summarize(orders):
    """Return the count and total of the orders as the dashboard shows them."""
    return {"count": len(orders), "total": settle(sum(order.total for order in orders))}
