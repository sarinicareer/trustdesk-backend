from datetime import datetime
from typing import Any

from sqlalchemy import (
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    JSON,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import DraftReplyStatus
from app.database.base import Base


class DraftReply(Base):
    __tablename__ = "draft_replies"

    draft_id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True,
    )

    ticket_id: Mapped[str] = mapped_column(
        ForeignKey("tickets.ticket_id"),
        nullable=False,
        index=True,
    )

    status: Mapped[DraftReplyStatus] = mapped_column(
        SqlEnum(
            DraftReplyStatus,
            name="draft_reply_status",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    )

    body: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    citations: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    sent_at: Mapped[datetime | None] = mapped_column(
    DateTime(timezone=True),
    nullable=True,
    )