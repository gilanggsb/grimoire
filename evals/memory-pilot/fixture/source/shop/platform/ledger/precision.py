from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def settle(value):
    """Settle an amount to whole cents the way the ledger does.

    Ties round away from zero, so credits mirror charges. The value is read
    through its text form first, so floats carry no binary error.
    """
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)
