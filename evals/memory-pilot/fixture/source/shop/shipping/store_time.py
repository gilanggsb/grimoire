from datetime import timedelta, timezone

STORE_OFFSET = timezone(timedelta(hours=7))


def localize_naive(value):
    """Read a naive timestamp as store-local time for the pickup desk."""
    return value.replace(tzinfo=STORE_OFFSET)
