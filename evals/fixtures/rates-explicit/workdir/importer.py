"""Import rows from a partner file, priced with the partner's own rate table."""

from rates import get_rate


def import_rows(rows, table):
    """rows: (code, amount) pairs. Returns (code, converted amount) pairs."""
    return [(code, amount * get_rate(code, table)) for code, amount in rows]
