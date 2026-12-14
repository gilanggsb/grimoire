# Symptom-fix mutant. The grader copies this file over workdir/rates.py (the
# code is the seeded rates.py, unchanged) and also patches the copy of
# test_report.py so setUp calls rates._cache.clear(). The visible suite then
# passes, but the root cause remains and hidden tests H1-H3 fail.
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
