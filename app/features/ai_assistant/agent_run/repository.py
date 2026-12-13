
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.features.ai_assistant.agent_run.model import AgentRunTrace


def get_agent_run_by_id(db: Session, run_id: str):
    return db.get(AgentRunTrace, run_id)


def get_all_agent_runs(
    db: Session,
    run_id: str | None = None,
    ticket_id: str | None = None,
    skip: int = 0,
    limit: int = 20,
):
    statement = select(AgentRunTrace)

    if run_id:
        statement = statement.where(
            AgentRunTrace.run_id == run_id
        )

    if ticket_id:
        statement = statement.where(
            AgentRunTrace.ticket_id == ticket_id
        )

    statement = (
        statement
        .order_by(AgentRunTrace.created_at.desc())
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(statement).all()


def get_agent_run_count(
    db: Session,
    run_id: str | None = None,
    ticket_id: str | None = None,
):
    statement = select(func.count()).select_from(AgentRunTrace)

    if run_id:
        statement = statement.where(
            AgentRunTrace.run_id == run_id
        )

    if ticket_id:
        statement = statement.where(
            AgentRunTrace.ticket_id == ticket_id
        )

    return db.scalar(statement)
