"""Tax rules by region."""

DEFAULT_RULES = {"ID": 0.11, "SG": 0.09, "US": 0.0}

_cache = {}


def get_tax_rate(region, rules=None):
    """Return the tax rate for a region, from `rules` or DEFAULT_RULES."""
    if region in _cache:
        return _cache[region]
    source = DEFAULT_RULES if rules is None else rules
    if region not in source:
        raise KeyError("unknown region: %s" % region)
    _cache[region] = source[region]
    return _cache[region]
