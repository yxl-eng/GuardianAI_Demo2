from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app
from app.repository import repository

client = TestClient(app)


def setup_function() -> None:
    repository.reset()


def test_cancel_paid_legacy_order_without_inventory_hold() -> None:
    """
    测试取消缺少 inventory_hold 字段的已支付历史订单。
    修复前会抛出 KeyError 导致 500 错误，修复后应返回 409 状态码。
    """
    response = client.post(
        "/orders/ord-200/cancel",
        headers={"X-User-Id": "user-2"}
    )
    
    # 修复后应返回 409 冲突状态码
    assert response.status_code == 409
    
    # 验证响应包含预期的错误信息（根据 OrderStateConflictError 异常处理器）
    json_response = response.json()
    assert "error" in json_response
    assert "已支付订单必须进入退款流程" in json_response["error"]