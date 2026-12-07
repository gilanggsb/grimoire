"""Invoice calculations."""

from billing.rounding import round_amount


def line_total_cents(unit_price, quantity):
    """Return a line total in cents."""
    return round_amount(float(unit_price) * quantity)
