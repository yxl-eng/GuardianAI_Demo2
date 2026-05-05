from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app
from app.repository import repository


client = TestClient(app)


def setup_function() -> None:
    repository.reset()


def test_cancel_paid_legacy_order_without_inventory_hold_returns_409() -> None:
    """
    测试取消已支付的遗留订单（如ord-200）时，
    修复前会因缺少inventory_hold字段而抛出KeyError（500内部错误），
    修复后应正确返回409状态码，提示用户进入退款流程。
    """
    # 使用触发incident的相同请求参数
    response = client.post(
        "/orders/ord-200/cancel",
        headers={"X-User-Id": "user-2"}
    )
    
    # 验证修复后的正确行为：返回409冲突状态码
    assert response.status_code == 409, f"期望409状态码，实际得到{response.status_code}"
    
    # 验证响应包含预期的错误信息
    error_data = response.json()
    assert "error" in error_data
    assert "已支付订单必须进入退款流程" in error_data["error"]
    
    # 验证订单状态未被错误修改
    order_response = client.get("/orders/ord-200", headers={"X-User-Id": "user-2"})
    order_data = order_response.json()
    assert order_data["status"] == "paid"  # 订单应保持已支付状态
    assert order_data["payment_status"] == "paid"