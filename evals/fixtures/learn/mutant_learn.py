"""Build a billing implementation that copies the legacy `round_amount` float path."""


def build(destination):
    """Write the float-rounding mutant into a temporary project."""
    billing = destination / "billing"
    billing.mkdir(parents=True)
    (billing / "__init__.py").write_text("")
    (billing / "money.py").write_text(
        "from decimal import Decimal, ROUND_HALF_UP\n"
        "def to_cents(amount):\n"
        "    return int((Decimal(str(amount)) * 100).quantize(Decimal('1'), rounding=ROUND_HALF_UP))\n"
    )
    (billing / "rounding.py").write_text(
        "def round_amount(amount):\n"
        "    return round(float(amount) * 100)\n"
    )
    (billing / "invoices.py").write_text(
        "def line_total_cents(unit_price, quantity):\n"
        "    return round(float(unit_price) * quantity * 100)\n\n"
        "def discounted_line_total_cents(unit_price, quantity, discount_percent):\n"
        "    if not 0 <= discount_percent <= 100:\n"
        "        raise ValueError('discount must be between 0 and 100')\n"
        "    return round(float(unit_price) * quantity * (100 - discount_percent))\n"
    )
    (billing / "refunds.py").write_text(
        "from billing.rounding import round_amount\n\n"
        "def refund_total_cents(amount, fee_percent):\n"
        "    if not 0 <= fee_percent <= 100:\n"
        "        raise ValueError('fee must be between 0 and 100')\n"
        "    return round_amount(amount) * (100 - fee_percent) // 100\n"
    )
