"""Statistical helpers."""


def mean(values):
    """Return the arithmetic mean."""
    if not values:
        raise ValueError("values must not be empty")
    return sum(values) / len(values)


def chunk(items, size):
    """Yield consecutive lists of at most size items."""
    if size <= 0:
        raise ValueError("size must be positive")
    for start in range(0, len(items), size):
        yield list(items[start:start + size])


def percentile(values, p):
    """Return a linearly interpolated percentile."""
    if not values:
        raise ValueError("values must not be empty")
    if not 0 <= p <= 100:
        raise ValueError("p must be between 0 and 100")
    ordered = sorted(values)
    position = (len(ordered) - 1) * p / 100
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction
