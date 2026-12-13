
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.features.tickets.model import Ticket
from app.features.ai_assistant.triage.model import TriageResult
from app.features.ai_assistant.agent_run.model import AgentRunTrace


def get_ticket_by_id(
    db: Session,
    ticket_id: str,
) -> Ticket | None:
    statement = select(Ticket).where(
        Ticket.ticket_id == ticket_id
    )

    return db.scalar(statement)


def add_triage_result(
    db: Session,
    triage_result: TriageResult,
) -> None:
    db.add(triage_result)


def add_agent_run(
    db: Session,
    agent_run: AgentRunTrace,
) -> None:
    db.add(agent_run)
