"""Deterministic sample data for tests and local runs."""
from datetime import datetime, timedelta

from db import Database

START = datetime(2026, 11, 1, 8, 0, 0)
STATUSES = ("paid", "pending", "refunded")
TIERS = ("basic", "silver", "gold")


def make_customers(count=20):
    return [{"id": n, "name": f"Customer {n:02d}", "tier": TIERS[n % 3]} for n in range(1, count + 1)]


def make_orders(count=300, customer_count=20):
    return [
        {
            "id": 1000 + n,
            "customer_id": n % customer_count + 1,
            "status": STATUSES[n % 3],
            "total": round(10 + (n * 37 % 500) / 3, 2),
            "created_at": START + timedelta(hours=5 * n),
            "note": f"order {n} " + "x" * 120,
        }
        for n in range(count)
    ]


def make_db(customer_count=20, order_count=300):
    return Database(make_customers(customer_count), make_orders(order_count, customer_count))
