
from pydantic import BaseModel, ConfigDict, Field, field_validator
from datetime import datetime

from app.core.enums import TicketChannel, TicketStatus
from app.features.customers.schemas import CustomerResponse
from app.features.orders.schemas import OrderResponse

class TicketCreate(BaseModel):
    customer_id: str = Field(min_length=1)
    order_id: str | None = None
    channel: TicketChannel
    subject: str = Field(min_length=3, max_length=500)
    body: str = Field(min_length=1)

    @field_validator("customer_id", "subject", "body")
    @classmethod
    def validate_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Field cannot be empty")
        return value.strip()

    @field_validator("order_id")
    @classmethod
    def validate_order_id(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()
            if not value:
                return None
        return value


class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ticket_id: str
    customer_id: str
    order_id: str | None
    channel: TicketChannel
    subject: str
    body: str
    created_at: datetime
    status: TicketStatus


class TicketListResponse(BaseModel):
    tickets: list[TicketResponse]
    total: int

class TicketContextResponse(BaseModel):
    ticket_id: str
    customer: CustomerResponse
    orders: list[OrderResponse]