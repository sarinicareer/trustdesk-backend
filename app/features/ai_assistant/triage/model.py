from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import TicketCategory, TicketPriority, TicketSentiment
from app.database.base import Base


class TriageResult(Base):
    __tablename__ = "triage_results"

    triage_id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True,
    )

    ticket_id: Mapped[str] = mapped_column(
        ForeignKey("tickets.ticket_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    category: Mapped[TicketCategory] = mapped_column(
        SqlEnum(
            TicketCategory,
            name="triage_category",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    )

    priority: Mapped[TicketPriority] = mapped_column(
        SqlEnum(
            TicketPriority,
            name="triage_priority",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    )

    sentiment: Mapped[TicketSentiment] = mapped_column(
        SqlEnum(
            TicketSentiment,
            name="triage_sentiment",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    )

    escalation_decision: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    reason_summary: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )