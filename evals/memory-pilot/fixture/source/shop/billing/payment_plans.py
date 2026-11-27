"""Payment plan helpers for the legacy checkout screen."""


def split_evenly(total_cents, count):
    """Equal shares of a payment. The first shares absorb the remainder."""
    base, extra = divmod(total_cents, count)
    return [base + (1 if position < extra else 0) for position in range(count)]


def split_by_percent(total_cents, percentages):
    """Shares of a payment by percentage, rounded one by one."""
    return [round(total_cents * share / 100) for share in percentages]
