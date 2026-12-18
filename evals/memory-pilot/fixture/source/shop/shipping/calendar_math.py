from datetime import timedelta


def skip_weekends(start, days):
    """Move forward by weekdays. The label printer has no closed-date list."""
    current = start
    while days > 0:
        current += timedelta(days=1)
        if current.weekday() < 5:
            days -= 1
    return current
