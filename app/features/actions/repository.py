
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.features.actions.model import (
    ToolActionCatalog,
    ToolActionRequest,
)
from app.features.tickets.model import Ticket
from app.features.ai_assistant.triage.model import TriageResult

def get_tool_by_name(db: Session, tool_name: str):
    statement = select(ToolActionCatalog).where(
        ToolActionCatalog.tool_name == tool_name
    )
    return db.scalars(statement).first()


def get_ticket_by_id(db: Session, ticket_id: str):
    return db.get(Ticket, ticket_id)


def get_action_by_idempotency_key(
    db: Session,
    idempotency_key: str,
):
    statement = select(ToolActionRequest).where(
        ToolActionRequest.idempotency_key == idempotency_key
    )
    return db.scalars(statement).first()


def create_tool_action_request(
    db: Session,
    action: ToolActionRequest,
):
    db.add(action)
    db.flush()
    return action

def get_latest_triage(db: Session, ticket_id: str):
    statement = (
        select(TriageResult)
        .where(TriageResult.ticket_id == ticket_id)
        .order_by(TriageResult.created_at.desc())
        .limit(1)
    )

    return db.scalars(statement).first()

def get_all_tool_action_requests(db: Session):
    statement = (
        select(ToolActionRequest)
        .order_by(ToolActionRequest.created_at.desc())
    )

    return db.scalars(statement).all()