
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.core.enums import (
    TicketCategory,
    TicketPriority,
    TicketSentiment,
)


class TriageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    triage_id: str
    ticket_id: str
    category: TicketCategory
    priority: TicketPriority
    sentiment: TicketSentiment
    escalation_decision: bool
    reason_summary: str
    created_at: datetime


class TriageAPIResponse(BaseModel):
    triage: TriageResponse
    run_id: str
