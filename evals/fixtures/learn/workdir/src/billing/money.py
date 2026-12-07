from decimal import Decimal, ROUND_HALF_UP


def to_cents(amount):
    """Convert a major-unit amount to integer cents using invoice rounding."""
    value = Decimal(str(amount)) * 100
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
