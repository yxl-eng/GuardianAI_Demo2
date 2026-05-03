from fastapi.testclient import TestClient
from app.main import app
from app.repository import repository

client = TestClient(app)

def setup_function() -> None:
    repository.reset()

def test_paid_legacy_order_cancellation_returns_conflict() -> None:
    """Test that cancelling a paid legacy order without inventory_hold returns 409 conflict."""
    # ord-200 is a paid legacy order without inventory_hold (see repository.py)
    response = client.post(
        "/orders/ord-200/cancel",
        headers={"X-User-Id": "user-2"}
    )
    
    # Before fix: returns 500 KeyError for 'inventory_hold'
    # After fix: should return 409 OrderStateConflictError
    assert response.status_code == 409
    assert response.json() == {"error": "paid orders must use the refund workflow"}

def test_paid_order_with_inventory_hold_also_returns_conflict() -> None:
    """Test that regular paid orders with inventory_hold also return 409."""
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
    
    # Simulate payment (update payment_status)
    order = repository.get("ord-test-paid")
    order["payment_status"] = "paid"
    repository.save(order)
    
    # Attempt to cancel
    response = client.post(
        "/orders/ord-test-paid/cancel",
        headers={"X-User-Id": "user-3"}
    )
    
    # Should also return 409, not KeyError
    assert response.status_code == 409
    assert response.json() == {"error": "paid orders must use the refund workflow"}

def test_unpaid_order_cancellation_still_works() -> None:
    """Regression test: ensure unpaid orders can still be cancelled."""
    # Create a new unpaid order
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