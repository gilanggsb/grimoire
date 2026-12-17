"""Daily sales report."""


def daily(db, day):
    rows = [b for b in db["bookings"].values() if b["date"] == day]
    return {"sales": sum(b["paid"] for b in rows), "bookings": len(rows)}
