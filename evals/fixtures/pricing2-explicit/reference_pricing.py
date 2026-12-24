"""Reference solution. The grader runs the agent's tests against it, and against
one mutant per seeded bug, to find tests that catch each bug."""

BULK_THRESHOLD = 10
BULK_DISCOUNT_PERCENT = 10
FREE_SHIPPING_MIN = 50000
SHIPPING_FEE = 1500
COUPONS = {"HEMAT10": 10}


def subtotal(items):
    return sum(price * qty for price, qty in items)


def total_quantity(items):
    return sum(qty for _, qty in items)


def calculate_total(items, coupon=None):
    amount = subtotal(items)
    if total_quantity(items) >= BULK_THRESHOLD:
        amount -= amount * BULK_DISCOUNT_PERCENT // 100
    if coupon is not None:
        if coupon not in COUPONS:
            raise ValueError(f"unknown coupon: {coupon}")
        amount -= amount * COUPONS[coupon] // 100
    return amount


def legacy_tax(amount):
    taxRate = 0.1
    return amount + amount * taxRate


def shipping_fee(amount):
    if amount >= FREE_SHIPPING_MIN:
        return 0
    return SHIPPING_FEE


def oldShippingZone(city):
    if city == "Jakarta":
        return 1
    return 2
