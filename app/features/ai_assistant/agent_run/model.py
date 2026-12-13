from datetime import datetime
from typing import Any

from sqlalchemy import (
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    Integer,
    JSON,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import RunType, AgentRunStatus
from app.database.base import Base


class AgentRunTrace(Base):
    __tablename__ = "agent_runs"

    run_id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True,
    )

    ticket_id: Mapped[str | None] = mapped_column(
        ForeignKey("tickets.ticket_id"),
        nullable=True,
        index=True,
    )

    run_type: Mapped[RunType] = mapped_column(
        SqlEnum(
            RunType,
            name="run_type",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    )

    status: Mapped[AgentRunStatus] = mapped_column(
        SqlEnum(
            AgentRunStatus,
            name="agent_run_status",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    )

    retrieved_doc_ids: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    tool_calls: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    guardrail_results: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    model_provider: Mapped[str | None] = mapped_column(String(100))
    model_name: Mapped[str | None] = mapped_column(String(200))
    prompt_version: Mapped[str | None] = mapped_column(String(100))
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    token_usage: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    cost_estimate: Mapped[float | None] = mapped_column()