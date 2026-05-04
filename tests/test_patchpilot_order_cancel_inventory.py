import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.repository import repository

client = TestClient(app)


def setup_function() -> None:
    repository.reset()


def test_cancel_paid_order_without_inventory_hold_should_not_crash() -> None:
    """
    测试取消没有inventory_hold字段的已支付订单时，
    应该返回409状态码和明确的错误信息，而不是500内部服务器错误。
    这是针对incident中ord-200订单的回归测试。
    """
    response = client.post(
        "/orders/ord-200/cancel",
        headers={"X-User-Id": "user-2"}
    )
    
    # 修复后应该返回409状态码，而不是500
    assert response.status_code == 409, f"期望409状态码，实际收到{response.status_code}"
    
    # 验证响应包含预期的错误信息
    json_response = response.json()
    assert "error" in json_response
    assert "已支付订单必须进入退款流程" in json_response["error"]
    
    # 确保没有触发KeyError导致的500错误
    assert response.status_code != 500, "不应触发KeyError导致的服务端错误"