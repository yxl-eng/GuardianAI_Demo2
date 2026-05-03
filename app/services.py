from __future__ import annotations

from app.models import OrderCreate, RefundRequest
from app.repository import OrderRepository, OrderRecord, repository


class OrderNotFoundError(RuntimeError):
    pass


class ForbiddenOrderActionError(RuntimeError):
    pass


class OrderStateConflictError(RuntimeError):
    pass


class InventoryError(RuntimeError):
    pass


class OrderService:
    def __init__(self, repo: OrderRepository) -> None:
        self.repo = repo

    def list_orders(self, user_id: str | None = None) -> list[OrderRecord]:
        orders = self.repo.list_orders()
        if user_id is None or user_id == "ops-admin":
            return orders
        return [order for order in orders if order["owner_id"] == user_id]

    def list_inventory(self) -> list[dict[str, object]]:
        return self.repo.list_inventory()

    def create_order(self, payload: OrderCreate, owner_id: str) -> OrderRecord:
        try:
            hold = self.repo.reserve_inventory(payload.item, payload.quantity)
        except (KeyError, ValueError) as exc:
            raise InventoryError(str(exc)) from exc
        order = {
            "order_id": payload.order_id,
            "owner_id": owner_id,
            "item": payload.item,
            "quantity": payload.quantity,
            "status": "created",
            "payment_status": "unpaid",
            "fulfillment_status": "reserved",
            "refund_status": None,
            "total_cents": payload.quantity * 12900,
            "inventory_hold": hold,
            "permissions": {owner_id: {"can_cancel": True}},
        }
        return self.repo.create(order)

    def get_order(self, order_id: str, user_id: str) -> OrderRecord:
        order = self._get_existing(order_id)
        if order["owner_id"] != user_id and user_id != "ops-admin":
            raise ForbiddenOrderActionError("order belongs to another user")
        return order

    def cancel_order(self, order_id: str, user_id: str) -> OrderRecord:
        order = self._get_existing(order_id)
        self._ensure_can_mutate(order, user_id)

        # BUG: paid legacy orders should return a clear 409 and require the refund flow.
        # Instead the service releases inventory before the paid-state guard. Legacy paid
        # orders do not have inventory_hold, so this raises KeyError and logs a 500.
        
        if order["payment_status"] == "paid":
            raise OrderStateConflictError("paid orders must use the refund workflow")
        if order["status"] in {"cancelled", "shipped"}:
            raise OrderStateConflictError(f"order is already {order['status']}")

        self._release_inventory_hold(order)

        order["status"] = "cancelled"
        order["fulfillment_status"] = "cancelled"
        return self.repo.save(order)

    def request_refund(self, order_id: str, user_id: str, payload: RefundRequest) -> OrderRecord:
        order = self._get_existing(order_id)
        self._ensure_can_mutate(order, user_id)
        if order["payment_status"] != "paid":
            raise OrderStateConflictError("only paid orders can enter the refund workflow")
        if order["fulfillment_status"] == "shipped":
            raise OrderStateConflictError("shipped orders require manual support review")
        order["refund_status"] = "requested"
        order["refund_reason"] = payload.reason
        order["status"] = "refund_requested"
        return self.repo.save(order)

    def _get_existing(self, order_id: str) -> OrderRecord:
        order = self.repo.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"order {order_id} not found")
        return order

    def _ensure_can_mutate(self, order: OrderRecord, user_id: str) -> None:
        if order["owner_id"] != user_id and user_id != "ops-admin":
            raise ForbiddenOrderActionError("order belongs to another user")
        permission = order.get("permissions", {}).get(order["owner_id"], {})
        if not permission.get("can_cancel", False):
            raise ForbiddenOrderActionError("user cannot mutate this order")

    def _release_inventory_hold(self, order: OrderRecord) -> None:
        hold = order.get("inventory_hold")
        if hold is None:
            return
        self.repo.release_inventory(hold)
        order["inventory_hold"] = hold


service = OrderService(repository)
