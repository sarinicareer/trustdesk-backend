from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import DraftReplyStatus


# ---------------------------------------------------------
# Common strict schema
# ---------------------------------------------------------

class StrictSchema(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )


# ---------------------------------------------------------
# LLM response schemas
# ---------------------------------------------------------

class RecommendedAction(StrictSchema):
    tool_name: str = Field(min_length=1)

    requires_human_approval: bool

    reason: str = Field(min_length=5)


class GeneratedDraftContent(StrictSchema):
    body: str = Field(min_length=10)

    citations: list[str]

    recommended_actions: list[RecommendedAction]

    escalation_required: bool

    escalation_reason: str | None


# ---------------------------------------------------------
# API response schemas
# ---------------------------------------------------------

class RecommendedActionResponse(BaseModel):
    tool_name: str

    requires_human_approval: bool

    reason: str

    action_id: str

    status: str


class DraftGenerateResponse(BaseModel):
    draft_id: str

    ticket_id: str

    status: DraftReplyStatus

    body: str

    citations: list[dict[str, Any]]

    recommended_actions: list[RecommendedActionResponse]

    run_id: str

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DraftSendResponse(BaseModel):
    message: str

    draft_id: str

    status: DraftReplyStatus

    sent_at: datetime

    model_config = ConfigDict(from_attributes=True)