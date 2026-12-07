"""Legacy amount helpers."""


def round_amount(amount):
    """Return a major-unit amount as integer cents."""
    return round(float(amount) * 100)
