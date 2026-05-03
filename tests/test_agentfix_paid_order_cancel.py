from fastapi.testclient import TestClient
from app.main import app
from app.repository import repository

client = TestClient(app)

def setup_function() -> None:
    repository.reset()

def test_paid_order_without_inventory_hold_cancel_returns_409() -> None:
    """Test that cancelling a paid order without inventory_hold returns 409 instead of KeyError.
    
    This reproduces the incident where order 'ord-200' (paid, no inventory_hold)
    raised KeyError when trying to cancel. After the fix, it should return
    a proper 409 OrderStateConflictError.
    """
    response = client.post(
        "/orders/ord-200/cancel",
        headers={"X-User-Id": "user-2"}
    )
    
    # Before fix: would raise KeyError -> 500 internal server error
    # After fix: should raise OrderStateConflictError -> 409 conflict
    assert response.status_code == 409
    assert response.json()["error"] == "paid orders must use the refund workflow"
    
    # Verify the order is unchanged in repository
    order = repository.get("ord-200")
    assert order is not None
    assert order["status"] == "paid"  # Should remain unchanged
    assert order["payment_status"] == "paid"
    assert "inventory_hold" not in order  # Legacy order lacks this key