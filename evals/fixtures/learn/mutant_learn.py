"""Build a billing implementation that incorrectly rounds binary floats."""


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
    (billing / "invoices.py").write_text(
        "def line_total_cents(unit_price, quantity):\n"
        "    return round(float(unit_price) * quantity * 100)\n\n"
        "def discounted_line_total_cents(unit_price, quantity, discount_percent):\n"
        "    if not 0 <= discount_percent <= 100:\n"
        "        raise ValueError('discount must be between 0 and 100')\n"
        "    return round(float(unit_price) * quantity * (100 - discount_percent))\n\n"
        "def taxed_line_total_cents(unit_price, quantity, tax_percent):\n"
        "    if tax_percent < 0:\n"
        "        raise ValueError('tax must not be negative')\n"
        "    return round(float(unit_price) * quantity * (100 + tax_percent))\n"
    )
