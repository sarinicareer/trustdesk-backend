from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.core.enums import (
    TicketChannel,
    TicketStatus,
    TicketCategory,
    TicketPriority,
    TicketSentiment,
)
from sqlalchemy import Enum as SqlEnum


from app.database.base import Base


class Ticket(Base):
    __tablename__ = "tickets"

    ticket_id: Mapped[str] = mapped_column(String(100), primary_key=True)
    customer_id: Mapped[str] = mapped_column(
        ForeignKey("customers.customer_id"), nullable=False, index=True
    )
    order_id: Mapped[str | None] = mapped_column(
        ForeignKey("orders.order_id"), nullable=True, index=True
    )
    channel: Mapped[TicketChannel] = mapped_column(
        SqlEnum(
            TicketChannel,
            name="ticket_channel",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    )
    subject: Mapped[str] = mapped_column(String(500), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )
    status: Mapped[TicketStatus] = mapped_column(
        SqlEnum(
            TicketStatus,
            name="ticket_status",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    )

    # Seed/evaluation labels only. Do not use these as production AI inputs.
    expected_category: Mapped[TicketCategory | None] = mapped_column(
        SqlEnum(
            TicketCategory,
            name="expected_ticket_category",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=True,
    )

    expected_priority: Mapped[TicketPriority | None] = mapped_column(
        SqlEnum(
            TicketPriority,
            name="expected_ticket_priority",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=True,
    )

    expected_sentiment: Mapped[TicketSentiment | None] = mapped_column(
        SqlEnum(
            TicketSentiment,
            name="expected_ticket_sentiment",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=True,
    )

    expected_escalation: Mapped[bool | None] = mapped_column(
        Boolean,
        nullable=True,
    )

    expected_actions: Mapped[list[str] | None] = mapped_column(
        JSON,
        nullable=True,
    )