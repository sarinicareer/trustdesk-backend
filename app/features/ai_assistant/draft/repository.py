
from sqlalchemy import select, desc
from sqlalchemy.orm import Session

from app.features.ai_assistant.draft.model import DraftReply
from app.features.ai_assistant.triage.model import TriageResult
from app.features.ai_assistant.agent_run.model import AgentRunTrace
from app.features.tickets.model import Ticket


def get_ticket_by_id(
    db: Session,
    ticket_id: str,
) -> Ticket | None:
    return db.get(Ticket, ticket_id)


def get_latest_triage(
    db: Session,
    ticket_id: str,
) -> TriageResult | None:
    statement = (
        select(TriageResult)
        .where(TriageResult.ticket_id == ticket_id)
        .order_by(desc(TriageResult.created_at))
        .limit(1)
    )

    return db.scalar(statement)


def add_draft(
    db: Session,
    draft: DraftReply,
) -> None:
    db.add(draft)


def add_agent_run(
    db: Session,
    agent_run: AgentRunTrace,
) -> None:
    db.add(agent_run)


def get_draft_by_id(
    db: Session,
    draft_id: str,
) -> DraftReply | None:
    return db.get(DraftReply, draft_id)
