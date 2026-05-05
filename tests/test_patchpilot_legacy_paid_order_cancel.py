from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app
from app.repository import repository


client = TestClient(app)


def setup_function() -> None:
    repository.reset()


def test_legacy_paid_order_cancel_returns_409_instead_of_keyerror() -> None:
    """
    验证取消遗留已支付订单（如 ord-200）时，返回 409 状态码和适当的错误信息，
    而不是因缺失 inventory_hold 字段而引发 KeyError。
    """
    response = client.post(
        "/orders/ord-200/cancel",
        headers={"X-User-Id": "user-2"}
    )
    
    # 修复后应返回 409 冲突，表示已支付订单必须进入退款流程
    assert response.status_code == 409
    
    # 断言响应包含公开的错误信息
    json_response = response.json()
    assert "error" in json_response
    assert "已支付订单必须进入退款流程" in json_response["error"]
    
    # 确保订单状态未改变（仍为 paid）
    order_response = client.get("/orders/ord-200", headers={"X-User-Id": "user-2"})
    assert order_response.status_code == 200
    assert order_response.json()["payment_status"] == "paid"
    assert order_response.json()["status"] == "paid"