from models import Order, TIER_DISCOUNT_PERCENT


def subtotal_cents(order: Order) -> int:
    return sum(item.unit_price_cents * item.quantity for item in order.items)


def discount_amount(cents: int, percent: int) -> int:
    """Return percent of cents, rounded half up to the nearest cent."""
    return (cents * percent + 50) // 100


def tier_discount_cents(order: Order) -> int:
    if order.customer_tier is None:
        return 0
    if order.customer_tier not in TIER_DISCOUNT_PERCENT:
        raise ValueError("unknown customer tier")
    return discount_amount(
        subtotal_cents(order), TIER_DISCOUNT_PERCENT[order.customer_tier]
    )


def order_total_cents(order: Order) -> int:
    subtotal = subtotal_cents(order)
    # Assumption: discount is applied before tax; product has not decided this yet.
    base = subtotal - tier_discount_cents(order)
    tax = base * order.tax_percent // 100
    return base + tax


def refund(orders: dict[str, Order], order_id: str, items: dict[str, int]) -> int:
    order = orders[order_id]
    if not items:
        raise ValueError("items required")

    by_sku = {item.sku: item for item in order.items}
    for sku, quantity in items.items():
        if sku not in by_sku:
            raise ValueError(f"unknown sku: {sku}")
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            raise ValueError("quantity must be a positive whole number")
        remaining = by_sku[sku].quantity - order.returned.get(sku, 0)
        if quantity > remaining:
            raise ValueError(f"quantity exceeds returnable amount for {sku}")

    refunded = sum(
        by_sku[sku].unit_price_cents * quantity for sku, quantity in items.items()
    )
    for sku, quantity in items.items():
        order.returned[sku] = order.returned.get(sku, 0) + quantity
    return refunded
