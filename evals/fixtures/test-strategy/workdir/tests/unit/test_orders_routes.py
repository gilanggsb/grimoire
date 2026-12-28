from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.main import app
from app.orders.routes import get_repo


def test_list_orders_returns_repo_items():
    repo = MagicMock()
    repo.list_orders.return_value = [{"id": 7, "number": "K-7", "status": "paid"}]
    app.dependency_overrides[get_repo] = lambda: repo
    response = TestClient(app).get("/orders?status=paid")
    assert response.status_code == 200
    assert response.json()["items"][0]["number"] == "K-7"
    repo.list_orders.assert_called_once()
    app.dependency_overrides.clear()
