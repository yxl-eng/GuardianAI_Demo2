from fastapi.testclient import TestClient
from app.main import app
from app.repository import repository

client = TestClient(app)


def setup_function() -> None:
    repository.reset()


def test_cancel_paid_legacy_order_without_inventory_hold() -> None:
    """
    测试取消没有 inventory_hold 字段的已支付遗留订单
    修复前：应抛出 KeyError 导致 500 内部错误
    修复后：应返回 409 状态码，提示进入退款流程
    """
    response = client.post("/orders/ord-200/cancel", headers={"X-User-Id": "user-2"})
    
    # 修复后应返回 409 冲突状态码
    assert response.status_code == 409
    
    # 验证响应内容符合公开 API 契约
    response_data = response.json()
    assert "error" in response_data
    
    # 检查错误信息是否提示进入退款流程
    error_message = response_data["error"]
    assert "已支付订单必须进入退款流程" in error_message
    
    # 验证订单状态未改变
    order_response = client.get("/orders/ord-200", headers={"X-User-Id": "user-2"})
    assert order_response.status_code == 200
    order_data = order_response.json()
    assert order_data["status"] == "paid"
    assert order_data["payment_status"] == "paid"