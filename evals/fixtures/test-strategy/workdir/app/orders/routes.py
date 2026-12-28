from datetime import date

from fastapi import APIRouter, Depends

from app.db import get_conn
from app.orders.models import OrderStatus
from app.orders.repo import OrderRepo

router = APIRouter()


def get_repo(conn=Depends(get_conn)) -> OrderRepo:
    return OrderRepo(conn)


def is_payment_late(order: dict) -> bool:
    return order["status"] == OrderStatus.PENDING.value and order["due_date"] is not None \
        and order["due_date"] < date.today()


@router.get("/orders")
def list_orders(status: OrderStatus | None = None, limit: int = 50, cursor: str | None = None,
                repo: OrderRepo = Depends(get_repo)):
    items = repo.list_orders(status, limit, int(cursor) if cursor else None)
    next_cursor = str(items[-1]["id"]) if len(items) == min(limit, 200) else None
    return {"items": items, "next_cursor": next_cursor}
