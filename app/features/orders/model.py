from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, ForeignKey, JSON, String, BigInteger
from sqlalchemy.orm import Mapped, mapped_column
from app.core.enums import OrderStatus, PaymentStatus
from sqlalchemy import Enum as SqlEnum

from app.database.base import Base


class Order(Base):
    __tablename__ = "orders"

    order_id: Mapped[str] = mapped_column(String(100), primary_key=True)
    customer_id: Mapped[str] = mapped_column(
        ForeignKey("customers.customer_id"), nullable=False, index=True
    )
    status: Mapped[OrderStatus] = mapped_column(
    SqlEnum(
        OrderStatus,
        name="order_status",
        native_enum=False,
        create_constraint=True,
        values_callable=lambda enum_cls: [item.value for item in enum_cls],
    ),
    nullable=False,
    )
    placed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    eligible_return_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    total: Mapped[int] = mapped_column(BigInteger, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    payment_status: Mapped[PaymentStatus] = mapped_column(
        SqlEnum(
            PaymentStatus,
            name="payment_status",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    )
    tracking_number: Mapped[str | None] = mapped_column(String(200))
    items: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON, nullable=False, default=list
    )