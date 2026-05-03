from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app
from app.repository import repository


client = TestClient(app)


def setup_function() -> None:
    repository.reset()


def test_cancel_legacy_paid_order_without_inventory_hold() -> None:
    """Regression test for KeyError when cancelling legacy paid orders without inventory_hold.
    
    Before fix: Raises KeyError 'inventory_hold' and returns 500
    After fix: Returns 409 OrderStateConflictError for paid orders
    """
    # Order ord-200 is a legacy paid order without inventory_hold (see repository.py)
    response = client.post(
        "/orders/ord-200/cancel",
        headers={"X-User-Id": "user-2"}
    )
    
    # Should return 409, not 500
    assert response.status_code == 409
    assert response.json()["error"] == "paid orders must use the refund workflow"
    
    # Verify order state hasn't changed
    order_response = client.get("/orders/ord-200", headers={"X-User-Id": "user-2"})
    assert order_response.status_code == 200
    order_data = order_response.json()
    assert order_data["status"] == "paid"
    assert order_data["payment_status"] == "paid"
    assert order_data["fulfillment_status"] == "allocating"


def test_cancel_paid_order_with_inventory_hold() -> None:
    """Ensure paid orders with inventory_hold also return 409 (not 500)."""
    # Create a paid order with inventory_hold
    response = client.post(
        "/orders",
        headers={"X-User-Id": "user-3"},
        json={
            "order_id": "ord-test-paid",
            "item": "risk-report",
            "quantity": 1
        }
    )
    assert response.status_code == 200
    
    # Manually mark as paid (simulating legacy import)
    order = repository.get("ord-test-paid")
    order["payment_status"] = "paid"
    repository.save(order)
    
    # Try to cancel - should get 409
    response = client.post(
        "/orders/ord-test-paid/cancel",
        headers={"X-User-Id": "user-3"}
    )
    assert response.status_code == 409
    assert response.json()["error"] == "paid orders must use the refund workflow"


def test_cancel_unpaid_order_with_inventory_hold() -> None:
    """Ensure normal cancellation still works for unpaid orders with inventory_hold."""
    # Create an unpaid order
    response = client.post(
        "/orders",
        headers={"X-User-Id": "user-4"},
        json={
            "order_id": "ord-test-unpaid",
            "item": "portfolio-audit",
            "quantity": 1
        }
    )
    assert response.status_code == 200
    
    # Cancel should succeed
    response = client.post(
        "/orders/ord-test-unpaid/cancel",
        headers={"X-User-Id": "user-4"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert response.json()["fulfillment_status"] == "cancelled"