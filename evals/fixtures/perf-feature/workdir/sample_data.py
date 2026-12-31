"""Deterministic sample data for tests and local runs."""
from datetime import datetime, timedelta

from db import Database

START = datetime(2026, 11, 1, 8, 0, 0)
STATUSES = ("paid", "shipped", "pending")


def make_customers(count=30):
    return [{"id": n, "name": f"Customer {n:02d}"} for n in range(1, count + 1)]


def make_orders(count=900, customer_count=30):
    orders = []
    for n in range(count):
        status = STATUSES[n % 3]
        orders.append({
            "id": 5000 + n,
            "customer_id": n % customer_count + 1,
            "status": status,
            "total": round(10 + (n * 37 % 500) / 3, 2),
            "created_at": START + timedelta(hours=3 * n),
            "tracking_number": f"TRK{n:05d}" if status == "shipped" else None,
        })
    return orders


def make_db(customer_count=30, order_count=900):
    return Database(make_customers(customer_count), make_orders(order_count, customer_count))
