
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import (
    TicketCategory,
    TicketPriority,
    TicketSentiment,
)

class TriagePrediction(BaseModel):
    """Validates the AI-generated triage result."""

    model_config = ConfigDict(extra="forbid")

    category: TicketCategory
    priority: TicketPriority
    sentiment: TicketSentiment
    escalation_decision: bool
    reason_summary: str = Field(
        min_length=10,
        max_length=2000,
    )


class TriageResponse(BaseModel):
    """API response after triage is completed."""

    model_config = ConfigDict(from_attributes=True)

    triage_id: str
    run_id: str
    ticket_id: str

    category: TicketCategory
    priority: TicketPriority
    sentiment: TicketSentiment
    escalation_decision: bool
    reason_summary: str

    created_at: datetime
