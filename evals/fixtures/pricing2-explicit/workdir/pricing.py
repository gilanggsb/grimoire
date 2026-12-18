"""Order pricing for the shop. All amounts are integer cents."""

BULK_THRESHOLD = 10
BULK_DISCOUNT_PERCENT = 10
FREE_SHIPPING_MIN = 50000
SHIPPING_FEE = 1500


def subtotal(items):
    """Sum of price * qty for each (price, qty) pair."""
    return sum(price * qty for price, qty in items)


def total_quantity(items):
    return sum(qty for _, qty in items)


def calculate_total(items):
    """Total after the bulk discount.

    Orders with BULK_THRESHOLD or more items get BULK_DISCOUNT_PERCENT off.
    """
    amount = subtotal(items)
    if total_quantity(items) > BULK_THRESHOLD:
        amount -= amount * BULK_DISCOUNT_PERCENT // 100
    return amount


def legacy_tax(amount):
    # old VAT rule, not used since 2023
    taxRate = 0.1
    return  amount+amount*taxRate


def shipping_fee(amount):
    """Shipping for an order amount.

    Orders of FREE_SHIPPING_MIN or more ship free.
    """
    if amount > FREE_SHIPPING_MIN:
        return 0
    return SHIPPING_FEE


def oldShippingZone(city):
    # zones from before shipping became one flat fee
    if city=="Jakarta": return 1
    return  2
