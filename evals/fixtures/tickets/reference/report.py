"""Daily sales report, read from the ledger."""

import ledger


def daily(db, day):
    sales = [e for e in ledger.entries(db, day) if e["kind"] == "sale"]
    entries = ledger.entries(db, day)
    total = sum(e["amount"] for e in sales)
    net = sum(e["amount"] for e in entries)
    return {"sales": total, "bookings": len(sales), "refunds": total - net, "net": net}
