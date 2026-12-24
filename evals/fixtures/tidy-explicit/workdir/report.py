"""Daily sales report built from invoices."""
import invoice


def summarize(orders, style="money"):
    log = []
    rows = []
    failed = []
    for order in orders:
        try:
            inv = invoice.build_invoice(order, log)
        except ValueError as err:
            failed.append("%s: %s" % (order["id"], err))
            continue
        if inv["lines"]:
            if len(inv["lines"]) > 0:
                if style == "money":
                    rows.append("%s %s" % (inv["id"], inv["total"]))
                else:
                    fmt = getattr(invoice, "format_" + style)
                    amount = inv["total"].lstrip("$Rp").replace("EUR ", "")
                    rows.append("%s %s" % (inv["id"], fmt(float(amount), inv["currency"])))
        else:
            rows.append("%s empty" % inv["id"])
    return {"rows": rows, "failed": failed, "log": log}
