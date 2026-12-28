from sqlalchemy import text

from app.orders.models import OrderStatus
from app.orders.repo import OrderRepo


def add(conn, number, status):
    conn.execute(text("INSERT INTO orders (number, customer_name, status, total) VALUES (:n, 'Ani', :s, 1000)"),
                 {"n": number, "s": status})


def test_list_orders_filters_by_status_newest_first(conn):
    add(conn, "K-1", "paid")
    add(conn, "K-2", "pending")
    add(conn, "K-3", "paid")
    rows = OrderRepo(conn).list_orders(OrderStatus.PAID, 50, None)
    assert [r["number"] for r in rows] == ["K-3", "K-1"]
