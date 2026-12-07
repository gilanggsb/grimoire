"""Account credits."""

from billing.rounding import round_amount


def credit_cents(amount, percent_bonus):
    """Return a credit including its bonus, in cents."""
    return round_amount(amount) * (100 + percent_bonus) // 100
