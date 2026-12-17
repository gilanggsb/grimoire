"""Daily sales report, read from the ledger."""

import ledger


def daily(db, day):
    sales = [e for e in ledger.entries(db, day) if e["kind"] == "sale"]
    return {"sales": sum(e["amount"] for e in sales), "bookings": len(sales)}
