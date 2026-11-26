from datetime import timezone


def as_utc(value):
    """Normalize naive (assumed UTC) and aware datetimes to aware UTC."""
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)
