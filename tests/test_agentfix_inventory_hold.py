from fastapi.testclient import TestClient
from app.main import app
from app.repository import repository

client = TestClient(app)


def setup_function() -> None:
    repository.reset()


def test_cancel_paid_order_without_inventory_hold() -> None:
    """
    测试取消缺少inventory_hold字段的已支付订单（如ord-200）
    修复前会抛出KeyError，修复后应返回409状态码和明确的错误信息
    """
    response = client.post(
        "/orders/ord-200/cancel",
        headers={"X-User-Id": "user-2"}
    )
    
    # 修复后应返回409状态码，而不是500
    assert response.status_code == 409
    
    # 验证响应包含正确的错误信息
    json_response = response.json()
    assert "error" in json_response
    assert json_response["error"] == "已支付订单必须进入退款流程"
