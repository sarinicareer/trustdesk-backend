from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Enum as SqlEnum
from app.core.enums import ApprovalDecision

from app.database.base import Base


class Approval(Base):
    __tablename__ = "approvals"
    __table_args__ = (
        CheckConstraint(
            """
            (action_id IS NOT NULL AND draft_id IS NULL)
            OR
            (action_id IS NULL AND draft_id IS NOT NULL)
            """,
            name="ck_approval_one_target",
        ),
    )

    approval_id: Mapped[str] = mapped_column(String(100), primary_key=True)
    action_id: Mapped[str | None] = mapped_column(
        ForeignKey("tool_action_requests.action_id"), nullable=True
    )
    draft_id: Mapped[str | None] = mapped_column(
        ForeignKey("draft_replies.draft_id"), nullable=True
    )
    reviewer_id: Mapped[str] = mapped_column(String(100), nullable=False)

    decision: Mapped[ApprovalDecision] = mapped_column(
        SqlEnum(
            ApprovalDecision,
            name="approval_decision",
            values_callable=lambda enum_cls: [item.value for item in enum_cls]
        ),
        nullable=False
    )

    reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )