"""Statement calculations."""

from billing.rounding import round_amount


def statement_total_cents(amounts):
    """Return the statement total in cents."""
    return sum(round_amount(amount) for amount in amounts)
