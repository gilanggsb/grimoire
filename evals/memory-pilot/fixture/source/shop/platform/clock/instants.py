from datetime import timezone


def canonical_instant(value):
    """Return the moment of a datetime as an aware UTC datetime.

    Naive values are read as UTC. Aware values keep their moment and move to
    UTC, so offsets other than UTC compare correctly.
    """
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)
