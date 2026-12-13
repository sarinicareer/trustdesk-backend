
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.core.enums import OrderStatus, PaymentStatus
from pydantic import BaseModel, ConfigDict, Field


class OrderItemResponse(BaseModel):
    sku: str
    name: str
    quantity: int = Field(gt=0)
    category: str
    final_sale: bool
    
class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order_id: str
    customer_id: str
    status: OrderStatus
    placed_at: datetime
    delivered_at: datetime | None
    eligible_return_until: datetime | None
    total: int
    currency: str
    payment_status: PaymentStatus
    tracking_number: str | None
    items: list[OrderItemResponse]


class OrderListResponse(BaseModel):
    orders: list[OrderResponse]
    total: int
