
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import (
    ApprovalDecision,
    RiskLevel,
    ToolActionStatus,
)

class ToolActionRequestCreate(BaseModel):
    ticket_id: str = Field(min_length=1)
    tool_name: str = Field(min_length=1)
    idempotency_key: str = Field(min_length=1, max_length=200)
    payload: dict[str, Any] = Field(default_factory=dict)


class ToolActionRequestResponse(BaseModel):
    action_id: str
    ticket_id: str
    tool_id: str
    tool_name: str
    payload: dict[str, Any]
    requires_human_approval: bool
    risk_level: RiskLevel
    status: ToolActionStatus
    idempotency_key: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ToolActionReviewRequest(BaseModel):
    decision: ApprovalDecision
    reason: str | None = None
