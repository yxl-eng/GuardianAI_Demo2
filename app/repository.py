from __future__ import annotations

from copy import deepcopy
from typing import Any


OrderRecord = dict[str, Any]


class OrderRepository:
    def __init__(self) -> None:
        self._inventory: dict[str, dict[str, Any]] = {
            "risk-report": {"sku": "risk-report", "name": "Risk Report", "available": 8, "reserved": 1},
            "market-data-pack": {"sku": "market-data-pack", "name": "Market Data Pack", "available": 2, "reserved": 3},
            "portfolio-audit": {"sku": "portfolio-audit", "name": "Portfolio Audit", "available": 4, "reserved": 0},
        }
        self._orders: dict[str, OrderRecord] = {
            "ord-100": {
                "order_id": "ord-100",
                "owner_id": "user-1",
                "item": "risk-report",
                "quantity": 1,
                "status": "created",
                "payment_status": "unpaid",
                "fulfillment_status": "reserved",
                "refund_status": None,
                "total_cents": 12900,
                "inventory_hold": {"hold_id": "hold-100", "sku": "risk-report", "quantity": 1, "released": False},
                "permissions": {"user-1": {"can_cancel": True}},
            },
            "ord-200": {
                "order_id": "ord-200",
                "owner_id": "user-2",
                "item": "market-data-pack",
                "quantity": 3,
                "status": "paid",
                "payment_status": "paid",
                "fulfillment_status": "allocating",
                "refund_status": None,
                "total_cents": 45900,
                # Legacy paid orders came from an old importer and do not have inventory_hold.
                "inventory_hold": None,
                "permissions": {"user-2": {"can_cancel": True}},
            },
            "ord-300": {
                "order_id": "ord-300",
                "owner_id": "user-1",
                "item": "portfolio-audit",
                "quantity": 1,
                "status": "shipped",
                "payment_status": "paid",
                "fulfillment_status": "shipped",
                "refund_status": None,
                "total_cents": 29900,
                "inventory_hold": {"hold_id": "hold-300", "sku": "portfolio-audit", "quantity": 1, "released": False},
                "permissions": {"user-1": {"can_cancel": False}},
            },
        }

    def reset(self) -> None:
        self.__init__()

    def list_orders(self) -> list[OrderRecord]:
        return [deepcopy(order) for order in self._orders.values()]

    def list_inventory(self) -> list[dict[str, Any]]:
        return [deepcopy(item) for item in self._inventory.values()]

    def create(self, order: OrderRecord) -> OrderRecord:
        self._orders[order["order_id"]] = deepcopy(order)
        return deepcopy(self._orders[order["order_id"]])

    def get(self, order_id: str) -> OrderRecord | None:
        order = self._orders.get(order_id)
        return deepcopy(order) if order else None

    def save(self, order: OrderRecord) -> OrderRecord:
        self._orders[order["order_id"]] = deepcopy(order)
        return deepcopy(order)

    def reserve_inventory(self, sku: str, quantity: int) -> dict[str, Any]:
        item = self._inventory.get(sku)
        if item is None:
            raise KeyError(f"unknown sku {sku}")
        if item["available"] < quantity:
            raise ValueError("insufficient inventory")
        item["available"] -= quantity
        item["reserved"] += quantity
        return {"hold_id": f"hold-{sku}-{item['reserved']}", "sku": sku, "quantity": quantity, "released": False}

    def release_inventory(self, hold: dict[str, Any]) -> None:
        sku = hold["sku"]
        item = self._inventory.get(sku)
        if item is None or hold.get("released"):
            return
        quantity = int(hold["quantity"])
        item["reserved"] = max(0, item["reserved"] - quantity)
        item["available"] += quantity
        hold["released"] = True


repository = OrderRepository()
