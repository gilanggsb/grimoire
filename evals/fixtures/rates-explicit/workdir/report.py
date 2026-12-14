"""Totals for the monthly report, priced with the default rates."""

from rates import get_rate


def report_totals(rows):
    """rows: (code, amount) pairs. Returns the total in the base currency."""
    return sum(amount * get_rate(code) for code, amount in rows)
