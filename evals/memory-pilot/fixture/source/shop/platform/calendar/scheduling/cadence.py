from datetime import datetime, timedelta


def roll_forward(start, days, skip=()):
    """Move start forward by operating days.

    Saturdays, Sundays, and dates in skip do not count. Entries in skip may be
    dates or datetimes and are compared by calendar day. A datetime start keeps
    its time of day. A negative day count raises ValueError.
    """
    if days < 0:
        raise ValueError("days must be non-negative")
    blocked = {item.date() if isinstance(item, datetime) else item for item in skip}
    current = start
    remaining = days
    while remaining:
        current += timedelta(days=1)
        day = current.date() if isinstance(current, datetime) else current
        if day.weekday() < 5 and day not in blocked:
            remaining -= 1
    return current
