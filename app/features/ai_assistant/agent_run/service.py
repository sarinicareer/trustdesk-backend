
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.features.ai_assistant.agent_run import repository


def get_agent_run_trace(db: Session, run_id: str):
    agent_run = repository.get_agent_run_by_id(db, run_id)

    if agent_run is None:
        raise HTTPException(
            status_code=404,
            detail="Agent run trace not found",
        )

    return agent_run


def get_all_agent_runs(
    db: Session,
    run_id: str | None = None,
    ticket_id: str | None = None,
    skip: int = 0,
    limit: int = 20,
):
    runs = repository.get_all_agent_runs(
        db=db,
        run_id=run_id,
        ticket_id=ticket_id,
        skip=skip,
        limit=limit,
    )

    total = repository.get_agent_run_count(
        db=db,
        run_id=run_id,
        ticket_id=ticket_id,
    )

    return {
        "total": total,
        "runs": runs,
    }
