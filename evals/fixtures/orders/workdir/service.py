from models import Order


def subtotal_cents(order: Order) -> int:
    return sum(item.unit_price_cents * item.quantity for item in order.items)


def discount_amount(cents: int, percent: int) -> int:
    """Return percent of cents, rounded half up to the nearest cent."""
    # Existing bug: this truncates fractional cents instead of rounding half up.
    return cents * percent // 100


def order_total_cents(order: Order) -> int:
    subtotal = subtotal_cents(order)
    tax = subtotal * order.tax_percent // 100
    return subtotal + tax
