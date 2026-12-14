"""Invoice calculations."""

from billing.money import to_cents


def line_total_cents(unit_price, quantity):
    """Return a line total in cents."""
    return to_cents(unit_price) * quantity
