
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.features.approvals.schemas import (
    ActionApprovalRequest,
    DraftApprovalRequest,
    DraftEditRequest,
    ApprovalResponse,
)

from app.features.approvals.service import (
    review_draft,
    edit_draft,
    get_draft_approval_history,
    review_tool_action,
    get_drafts,
)

from app.features.customers.model import User
from app.auth.dependencies import require_access


router = APIRouter(
    prefix="/drafts",
    tags=["Draft Approvals"],
)


# Get drafts - All employees
@router.get("")
def list_drafts(
    status: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access(
            "support_agent",
            "support_manager",
            "admin",
        )
    ),
):
    return get_drafts(db, status)


# Review draft - Support manager only
@router.post(
    "/{draft_id}/review",
    response_model=ApprovalResponse,
)
def review_draft_endpoint(
    draft_id: str,
    request: DraftApprovalRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_manager")
    ),
):
    return review_draft(
        db,
        draft_id,
        request,
        reviewer_id=current_user.user_id,
    )


# Edit draft - Support agent only
@router.put("/{draft_id}/edit")
def edit_draft_endpoint(
    draft_id: str,
    request: DraftEditRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent")
    ),
):
    return edit_draft(
        db,
        draft_id,
        request,
        reviewer_id=current_user.user_id,
    )


# View approval history - All employees
@router.get(
    "/{draft_id}/history",
    response_model=list[ApprovalResponse],
)
def get_draft_history_endpoint(
    draft_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access(
            "support_agent",
            "support_manager",
            "admin",
        )
    ),
):
    return get_draft_approval_history(db, draft_id)


# Review tool action - Support manager only
@router.post(
    "/actions/{action_id}/review",
    response_model=ApprovalResponse,
)
def review_tool_action_endpoint(
    action_id: str,
    request: ActionApprovalRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_manager")
    ),
):
    return review_tool_action(
        db,
        action_id,
        request,
        reviewer_id=current_user.user_id,
    )
