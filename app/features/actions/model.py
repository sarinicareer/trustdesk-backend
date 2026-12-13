from datetime import datetime
from typing import Any
from sqlalchemy import Enum as SqlEnum

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    JSON,
    String,
    Text,
    UniqueConstraint,
    func,
)
from app.core.enums import ToolActionStatus, RiskLevel

from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ToolActionCatalog(Base):
    __tablename__ = "tool_action_catalog"

    tool_id: Mapped[str] = mapped_column(String(100), primary_key=True)

    tool_name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )

    description: Mapped[str] = mapped_column(Text, nullable=False)

    risk_level: Mapped[RiskLevel] = mapped_column(
        SqlEnum(
            RiskLevel,
            name="tool_risk_level",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    )

    requires_human_approval: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    allowed_categories: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    required_fields: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    metadata_json: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
    )

class ToolActionRequest(Base):
    __tablename__ = "tool_action_requests"

    __table_args__ = (
        UniqueConstraint(
            "idempotency_key",
            name="uq_tool_action_idempotency_key",
        ),
    )

    action_id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True,
    )

    ticket_id: Mapped[str] = mapped_column(
        ForeignKey("tickets.ticket_id"),
        nullable=False,
        index=True,
    )

    tool_id: Mapped[str] = mapped_column(
        ForeignKey("tool_action_catalog.tool_id"),
        nullable=False,
    )

    payload: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
    )

    requires_human_approval: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    status: Mapped[ToolActionStatus] = mapped_column(
        SqlEnum(
            ToolActionStatus,
            name="tool_action_status",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    )

    risk_level: Mapped[RiskLevel] = mapped_column(
        SqlEnum(
            RiskLevel,
            name="tool_action_request_risk_level",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    )

    idempotency_key: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
