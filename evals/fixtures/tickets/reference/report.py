"""Daily sales report."""


def daily(db, day):
    rows = [b for b in db["bookings"].values() if b["date"] == day]
    refunds = sum(r["paid_back"] for r in db.get("refunds", []) if r["date"] == day)
    sales = sum(b["paid"] for b in rows)
    return {"sales": sales, "bookings": len(rows), "refunds": refunds, "net": sales - refunds}
