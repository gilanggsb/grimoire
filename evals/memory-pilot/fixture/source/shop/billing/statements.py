from decimal import Decimal

from shop.platform.ledger.precision import settle


def statement_total(lines):
    """Total of statement lines as a Decimal, as the first exports expect."""
    return settle(sum((Decimal(str(line)) for line in lines), Decimal("0")))
