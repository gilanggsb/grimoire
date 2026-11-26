from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def money(value):
    """Return a currency Decimal rounded using retail half-up rules."""
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)
