from fastapi.testclient import TestClient
from app.main import app
from app.repository import repository

client = TestClient(app)

def setup_function() -> None:
    repository.reset()

def test_non_owner_cannot_cancel_order() -> None:
    """Test that a user not in order permissions receives 403 Forbidden, not KeyError."""
    # user-2 is not in permissions for ord-100 (only user-1 is)
    response = client.post(
        "/orders/ord-100/cancel",
        headers={"X-User-Id": "user-2"}
    )
    
    # Should return 403 Forbidden, not raise KeyError
    assert response.status_code == 403
    assert "error" in response.json()
    assert "user cannot cancel this order" in response.json()["error"]

def test_owner_can_still_cancel_order() -> None:
    """Test that owner (user-1) can still cancel ord-100 successfully."""
    response = client.post(
        "/orders/ord-100/cancel",
        headers={"X-User-Id": "user-1"}
    )
    
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

def test_user_without_cancel_permission() -> None:
    """Test edge case where user is in permissions but can_cancel is False."""
    # First, create an order with a user who has can_cancel: False
    create_response = client.post(
        "/orders",
        headers={"X-User-Id": "user-3"},
        json={"order_id": "ord-300", "item": "test-item", "quantity": 1}
    )
    assert create_response.status_code == 200
    
    # Modify the order to have can_cancel: False for user-3
    order = repository.get("ord-300")
    order["permissions"]["user-3"]["can_cancel"] = False
    repository.save(order)
    
    # Now user-3 should get 403 when trying to cancel
    response = client.post(
        "/orders/ord-300/cancel",
        headers={"X-User-Id": "user-3"}
    )
    
    assert response.status_code == 403
    assert "user cannot cancel this order" in response.json()["error"]