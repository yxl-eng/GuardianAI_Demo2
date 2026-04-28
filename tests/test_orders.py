from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app
from app.repository import repository


client = TestClient(app)


def setup_function() -> None:
    repository.reset()


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_owner_can_cancel_order() -> None:
    response = client.post("/orders/ord-100/cancel", headers={"X-User-Id": "user-1"})
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


def test_owner_can_read_order() -> None:
    response = client.get("/orders/ord-200", headers={"X-User-Id": "user-2"})
    assert response.status_code == 200
    assert response.json()["order_id"] == "ord-200"
