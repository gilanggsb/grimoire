"""Currency rates: units of the base currency per one unit of a currency."""

DEFAULT_RATES = {"USD": 1.0, "EUR": 0.5, "IDR": 0.0001}

_cache = {}


def get_rate(code, table=None):
    """Return the rate for a currency code, from `table` or DEFAULT_RATES."""
    if code in _cache:
        return _cache[code]
    source = DEFAULT_RATES if table is None else table
    if code not in source:
        raise KeyError("unknown currency: %s" % code)
    _cache[code] = source[code]
    return _cache[code]
