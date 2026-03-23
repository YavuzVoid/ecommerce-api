from pydantic import BaseModel
from typing import List
from datetime import datetime


class OrderItemResponse(BaseModel):
    product_id: int
    quantity: int
    price: float
    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: int
    total_price: float
    status: str
    created_at: datetime
    items: List[OrderItemResponse]
    model_config = {"from_attributes": True}


class OrderStatusUpdate(BaseModel):
    status: str
