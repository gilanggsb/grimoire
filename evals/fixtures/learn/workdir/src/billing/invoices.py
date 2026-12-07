"""Invoice calculations."""


def line_total_cents(unit_price, quantity):
    """Return a line total in cents."""
    return round(float(unit_price) * quantity * 100)
