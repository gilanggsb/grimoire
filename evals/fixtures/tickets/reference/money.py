"""Money helpers. Amounts are integer cents in every module; only cli.py formats them."""


def parse(text):
    """'12.35' -> 1235."""
    whole, _, frac = text.strip().partition(".")
    if not whole.isdigit() or (frac and (not frac.isdigit() or len(frac) > 2)):
        raise ValueError(f"bad amount: {text!r}")
    return int(whole) * 100 + int(frac.ljust(2, "0") or 0)


def fmt(cents):
    """1235 -> '12.35', -50 -> '-0.50'."""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"


def pct(cents, percent):
    """`percent` percent of `cents`, rounded down to whole cents (discounts)."""
    return cents * percent // 100


def round_pct(cents, percent):
    """`percent` percent of `cents`, rounded to the nearest cent, half a cent up (fees, surcharges)."""
    return (cents * percent + 50) // 100


def split(cents, parts):
    """Split `cents` into `parts` shares that add up exactly; the first shares get the extra cents."""
    base, extra = divmod(cents, parts)
    return [base + 1 if i < extra else base for i in range(parts)]
