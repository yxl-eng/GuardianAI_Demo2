from __future__ import annotations

from copy import deepcopy
from typing import Any


OrderRecord = dict[str, Any]


class OrderRepository:
    def __init__(self) -> None:
        self._orders: dict[str, OrderRecord] = {
            "ord-100": {
                "order_id": "ord-100",
                "owner_id": "user-1",
                "item": "risk-report",
                "quantity": 1,
                "status": "created",
                "permissions": {"user-1": {"can_cancel": True}},
            },
            "ord-200": {
                "order_id": "ord-200",
                "owner_id": "user-2",
                "item": "market-data-pack",
                "quantity": 3,
                "status": "created",
                "permissions": {"user-2": {"can_cancel": True}},
            },
        }

    def reset(self) -> None:
        self.__init__()

    def create(self, order: OrderRecord) -> OrderRecord:
        self._orders[order["order_id"]] = deepcopy(order)
        return deepcopy(self._orders[order["order_id"]])

    def get(self, order_id: str) -> OrderRecord | None:
        order = self._orders.get(order_id)
        return deepcopy(order) if order else None

    def save(self, order: OrderRecord) -> OrderRecord:
        self._orders[order["order_id"]] = deepcopy(order)
        return deepcopy(order)


repository = OrderRepository()
