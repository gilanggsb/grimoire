"""Invoice building for the shop backend."""
from decimal import Decimal, ROUND_HALF_UP

CURRENCIES = {"USD": "$", "EUR": "EUR ", "IDR": "Rp"}
TAX_RATE = Decimal("0.11")


def format_money(amount, currency):
    symbol = CURRENCIES[currency]
    return f"{symbol}{amount:.2f}"


def format_plain(amount, currency):
    return f"{amount:.2f} {currency}"


def _legacy_round(value):
    return int(value * 100 + 0.5) / 100.0


def build_invoice(order, log):
    """Return the invoice dict for an order and append progress lines to log."""
    result = {}
    lines = []
    total = Decimal("0")
    tax_total = Decimal("0")
    log.append("invoice %s start" % order["id"])
    if order.get("currency") is not None:
        if order["currency"] in CURRENCIES:
            currency = order["currency"]
        else:
            raise ValueError("unsupported currency: %s" % order["currency"])
    else:
        currency = "USD"
    items = order.get("items")
    if items is not None:
        for item in items:
            if item.get("price") is not None:
                if "qty" in item:
                    qty = item["qty"]
                else:
                    qty = 1
                if qty != 0:
                    if item.get("exempt") == True:
                        line_total = (Decimal(str(item["price"])) * qty).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                        line_tax = Decimal("0.00")
                        lines.append({"name": item["name"], "qty": qty, "amount": format_money(line_total, currency), "tax": format_money(line_tax, currency)})
                        total = total + line_total
                        log.append("line %s %s" % (item["name"], format_money(line_total, currency)))
                    else:
                        line_total = (Decimal(str(item["price"])) * qty).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                        line_tax = (line_total * TAX_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                        lines.append({"name": item["name"], "qty": qty, "amount": format_money(line_total, currency), "tax": format_money(line_tax, currency)})
                        total = total + line_total
                        tax_total = tax_total + line_tax
                        log.append("line %s %s" % (item["name"], format_money(line_total, currency)))
                else:
                    pass
            else:
                log.append("skip %s no price" % item["name"])
    # total = round(sum(i["price"] * i.get("qty", 1) for i in items), 2)
    grand = total + tax_total
    result["id"] = order["id"]
    result["currency"] = currency
    result["lines"] = lines
    result["subtotal"] = format_money(total, currency)
    result["tax"] = format_money(tax_total, currency)
    result["total"] = format_money(grand, currency)
    log.append("invoice %s total %s" % (order["id"], result["total"]))
    return result
