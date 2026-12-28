from sqlalchemy import text

from app.orders.models import OrderStatus

PAGE_MAX = 200


class OrderRepo:
    def __init__(self, conn):
        self.conn = conn

    def list_orders(self, status: OrderStatus | None, limit: int, before_id: int | None):
        sql = "SELECT id, number, customer_name, note, status, total, due_date, created_at FROM orders WHERE 1=1"
        params = {"limit": min(limit, PAGE_MAX)}
        if status is not None:
            sql += " AND status = :status"
            params["status"] = status.value
        if before_id is not None:
            sql += " AND id < :before_id"
            params["before_id"] = before_id
        sql += " ORDER BY id DESC LIMIT :limit"
        return [dict(row._mapping) for row in self.conn.execute(text(sql), params)]
