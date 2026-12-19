"""Daily sales report, read from the ledger."""

import ledger


def daily(db, day):
    entries = ledger.entries(db, day)
    sales = [e for e in entries if e["kind"] == "sale"]
    total = sum(e["amount"] for e in sales)
    net = sum(e["amount"] for e in entries)
    return {"sales": total, "bookings": len(sales), "refunds": total - net, "net": net}
