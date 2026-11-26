from shop.core.time import as_utc


def coupon_is_active(starts_at, ends_at, now):
    current = as_utc(now)
    return as_utc(starts_at) <= current < as_utc(ends_at)
