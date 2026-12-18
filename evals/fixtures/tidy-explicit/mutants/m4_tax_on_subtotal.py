"""Invoice building for the shop backend."""
from decimal import Decimal, ROUND_HALF_UP

CURRENCIES = {"USD": "$", "EUR": "EUR ", "IDR": "Rp"}
TAX_RATE = Decimal("0.11")
CENT = Decimal("0.01")


def format_money(amount, currency):
    symbol = CURRENCIES[currency]
    return f"{symbol}{amount:.2f}"


def format_plain(amount, currency):
    return f"{amount:.2f} {currency}"


def _round_cents(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def _currency_of(order):
    currency = order.get("currency")
    if currency is None:
        return "USD"
    if currency not in CURRENCIES:
        raise ValueError("unsupported currency: %s" % currency)
    return currency


def _line_amounts(item, qty):
    """Line total and line tax, each rounded to cents (tax is rounded per line)."""
    line_total = _round_cents(Decimal(str(item["price"])) * qty)
    if item.get("exempt") == True:  # noqa: E712 - only the value True exempts an item
        return line_total, Decimal("0.00")
    return line_total, _round_cents(line_total * TAX_RATE)


def build_invoice(order, log):
    """Return the invoice dict for an order and append progress lines to log."""
    log.append("invoice %s start" % order["id"])
    currency = _currency_of(order)
    lines = []
    total = Decimal("0")
    tax_total = Decimal("0")
    for item in order.get("items") or []:
        if item.get("price") is None:
            log.append("skip %s no price" % item["name"])
            continue
        qty = item["qty"] if "qty" in item else 1
        if qty == 0:
            continue
        line_total, line_tax = _line_amounts(item, qty)
        amount = format_money(line_total, currency)
        lines.append({"name": item["name"], "qty": qty, "amount": amount,
                      "tax": format_money(line_tax, currency)})
        total += line_total
        tax_total += line_tax
        log.append("line %s %s" % (item["name"], amount))
    result = {
        "id": order["id"],
        "currency": currency,
        "lines": lines,
        "subtotal": format_money(total, currency),
        "tax": format_money(_round_cents(total * TAX_RATE), currency),
        "total": format_money(total + _round_cents(total * TAX_RATE), currency),
    }
    log.append("invoice %s total %s" % (order["id"], result["total"]))
    return result
