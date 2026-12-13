
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.features.evaluations.schemas import (
    EvalRunCreate,
    EvalRunResponse,
    EvalRunListResponse,
)

from app.features.evaluations.service import (
    run_evaluation,
    get_evaluation_run,
    list_evaluation_runs,
)

from app.features.customers.model import User
from app.auth.dependencies import require_access


router = APIRouter(
    prefix="/eval-runs",
    tags=["Evaluations"],
)


# Run evaluations - All employees
@router.post(
    "",
    response_model=EvalRunResponse,
)
def create_evaluation_run(
    request: EvalRunCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent", "support_manager", "admin")
    ),
):
    return run_evaluation(db, request.case_ids)


# List evaluation runs - All employees
@router.get(
    "",
    response_model=EvalRunListResponse,
)
def get_evaluation_runs(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent", "support_manager", "admin")
    ),
):
    return list_evaluation_runs(db, skip, limit)


# Get a single evaluation run - All employees
@router.get(
    "/{evalRunId}",
    response_model=EvalRunResponse,
)
def get_evaluation_run_details(
    evalRunId: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent", "support_manager", "admin")
    ),
):
    return get_evaluation_run(db, evalRunId)
