from __future__ import annotations

from app.models import OrderCreate
from app.repository import OrderRepository, OrderRecord, repository


class OrderNotFoundError(RuntimeError):
    pass


class ForbiddenOrderActionError(RuntimeError):
    pass


class OrderService:
    def __init__(self, repo: OrderRepository) -> None:
        self.repo = repo

    def create_order(self, payload: OrderCreate, owner_id: str) -> OrderRecord:
        order = {
            "order_id": payload.order_id,
            "owner_id": owner_id,
            "item": payload.item,
            "quantity": payload.quantity,
            "status": "created",
            "permissions": {owner_id: {"can_cancel": True}},
        }
        return self.repo.create(order)

    def get_order(self, order_id: str, user_id: str) -> OrderRecord:
        order = self.repo.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"order {order_id} not found")
        if order["owner_id"] != user_id:
            raise ForbiddenOrderActionError("order belongs to another user")
        return order

    def cancel_order(self, order_id: str, user_id: str) -> OrderRecord:
        order = self.repo.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"order {order_id} not found")

        # BUG: non-owner users are absent from permissions and this raises KeyError.
        user_permissions = order["permissions"].get(user_id)
        if user_permissions is None or not user_permissions["can_cancel"]:
            raise ForbiddenOrderActionError("user cannot cancel this order")

        order["status"] = "cancelled"
        return self.repo.save(order)


service = OrderService(repository)
