from datetime import timedelta


def add_business_days(start, days, holidays=()):
    """Move forward by working days, excluding weekends and holidays."""
    if days < 0:
        raise ValueError("days must be non-negative")
    blocked = set(holidays)
    current = start
    remaining = days
    while remaining:
        current += timedelta(days=1)
        if current.weekday() < 5 and current not in blocked:
            remaining -= 1
    return current
