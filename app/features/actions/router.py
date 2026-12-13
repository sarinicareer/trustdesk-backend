
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.features.actions.schemas import (
    ToolActionRequestCreate,
    ToolActionRequestResponse,
)

from app.features.actions import service

from app.features.customers.model import User
from app.auth.dependencies import require_access

router = APIRouter(
    prefix="/actions",
    tags=["Tool Actions"],
)


# Request tool action - Support agent only
@router.post(
    "/request",
    response_model=ToolActionRequestResponse,
)
def request_tool_action(
    request_data: ToolActionRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent")
    ),
):
    return service.request_tool_action(
        db,
        request_data,
    )


# Execute approved action - Support manager or admin
@router.post("/{action_id}/execute")
def execute_tool_action_endpoint(
    action_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent", "support_manager", "admin")
    ),
):
    return service.execute_tool_action(
        db,
        action_id,
    )

# Get all tool action requests - All employees
@router.get("/")
def get_all_tool_actions_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent", "support_manager", "admin")
    ),
):
    return service.get_all_tool_actions(db)
