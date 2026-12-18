from shop.platform.clock.instants import canonical_instant


def coupon_is_active(starts_at, ends_at, now):
    current = canonical_instant(now)
    return canonical_instant(starts_at) <= current < canonical_instant(ends_at)
