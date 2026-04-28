from __future__ import annotations

from pydantic import BaseModel, Field


class OrderCreate(BaseModel):
    order_id: str = Field(min_length=3)
    item: str = Field(min_length=1)
    quantity: int = Field(gt=0)


class OrderView(BaseModel):
    order_id: str
    owner_id: str
    item: str
    quantity: int
    status: str
