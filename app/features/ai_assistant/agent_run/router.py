
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.features.ai_assistant.agent_run.schemas import (
    AgentRunListResponse,
    AgentRunTraceResponse,
)

from app.features.ai_assistant.agent_run import service

from app.features.customers.model import User
from app.auth.dependencies import require_access
from fastapi import APIRouter, Depends, Query

router = APIRouter(
    prefix="/agent-runs",
    tags=["Agent Run Traces"],
)


# View agent run trace - All employees
@router.get(
    "/{run_id}",
    response_model=AgentRunTraceResponse,
)
def get_agent_run_trace(
    run_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access(
            "support_agent",
            "support_manager",
            "admin",
        )
    ),
):
    return service.get_agent_run_trace(db, run_id)


# View all agent run traces - All employees
@router.get(
    "/",
    response_model=AgentRunListResponse,
)
def get_all_agent_runs(
    run_id: str | None = Query(default=None),
    ticket_id: str | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access(
            "support_agent",
            "support_manager",
            "admin",
        )
    ),
):
    return service.get_all_agent_runs(
        db=db,
        run_id=run_id,
        ticket_id=ticket_id,
        skip=skip,
        limit=limit,
    )
