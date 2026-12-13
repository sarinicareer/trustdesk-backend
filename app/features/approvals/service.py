
import uuid

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.enums import (
    ApprovalDecision,
    DraftReplyStatus,
    ToolActionStatus,
)

from app.features.approvals.model import Approval
from app.features.approvals.repository import (
    create_approval
)
from app.features.customers.model import User
from app.features.ai_assistant.draft.model import DraftReply
from app.features.actions.model import ToolActionRequest

from app.features.approvals.schemas import (
    DraftApprovalRequest,
    DraftEditRequest,
    ActionApprovalRequest,
)


def review_draft(
    db: Session,
    draft_id: str,
    request: DraftApprovalRequest,
    reviewer_id: str,
):
    try:
        draft = db.get(DraftReply, draft_id)

        if not draft:
            raise HTTPException(
                status_code=404,
                detail="Draft not found",
            )

        if draft.status == DraftReplyStatus.SENT:
            raise HTTPException(
                status_code=400,
                detail="A sent draft cannot be reviewed",
            )

        if draft.status not in (
            DraftReplyStatus.GENERATED,
            DraftReplyStatus.EDITED,
        ):
            raise HTTPException(
                status_code=400,
                detail="Draft cannot be reviewed in its current status",
            )

        approval = Approval(
            approval_id=f"approval_{uuid.uuid4().hex}",
            draft_id=draft_id,
            action_id=None,
            reviewer_id=reviewer_id,
            decision=request.decision,
            reason=request.reason,
        )

        create_approval(db, approval)

        if request.decision == ApprovalDecision.APPROVED:
            draft.status = DraftReplyStatus.APPROVED

        elif request.decision == ApprovalDecision.REJECTED:
            draft.status = DraftReplyStatus.REJECTED

        elif request.decision == ApprovalDecision.NEEDS_CHANGES:
            draft.status = DraftReplyStatus.EDITED

        db.commit()
        db.refresh(approval)

        return approval

    except Exception:
        db.rollback()
        raise


def review_tool_action(
    db: Session,
    action_id: str,
    request: ActionApprovalRequest,
    reviewer_id: str,
):
    try:
        action = db.get(ToolActionRequest, action_id)

        if not action:
            raise HTTPException(
                status_code=404,
                detail="Tool action not found",
            )

        if action.status != ToolActionStatus.APPROVAL_REQUIRED:
            raise HTTPException(
                status_code=400,
                detail="Tool action is not waiting for approval",
            )

        if not action.requires_human_approval:
            raise HTTPException(
                status_code=400,
                detail="This action does not require human approval",
            )

        if request.decision not in (
            ApprovalDecision.APPROVED,
            ApprovalDecision.REJECTED,
        ):
            raise HTTPException(
                status_code=400,
                detail="Only approved or rejected decisions are allowed for tool actions",
            )

        approval = Approval(
            approval_id=f"approval_{uuid.uuid4().hex}",
            draft_id=None,
            action_id=action_id,
            reviewer_id=reviewer_id,
            decision=request.decision,
            reason=request.reason,
        )

        create_approval(db, approval)

        if request.decision == ApprovalDecision.APPROVED:
            action.status = ToolActionStatus.APPROVED
        else:
            action.status = ToolActionStatus.REJECTED

        db.commit()
        db.refresh(approval)

        return approval

    except Exception:
        db.rollback()
        raise


def edit_draft(
    db: Session,
    draft_id: str,
    request: DraftEditRequest,
    reviewer_id: str,
):
    try:
        draft = db.get(DraftReply, draft_id)

        if not draft:
            raise HTTPException(
                status_code=404,
                detail="Draft not found",
            )

        if draft.status not in (
            DraftReplyStatus.GENERATED,
            DraftReplyStatus.EDITED,
        ):
            raise HTTPException(
                status_code=400,
                detail="Only generated or edited drafts can be edited",
            )

        draft.body = request.body
        draft.status = DraftReplyStatus.EDITED

        approval = Approval(
            approval_id=f"approval_{uuid.uuid4().hex}",
            draft_id=draft_id,
            action_id=None,
            reviewer_id=reviewer_id,
            decision=ApprovalDecision.NEEDS_CHANGES,
            reason=request.reason or "Draft edited by support agent.",
        )

        create_approval(db, approval)

        db.commit()
        db.refresh(draft)
        db.refresh(approval)

        return {
            "draft": draft,
            "approval": approval,
        }

    except Exception:
        db.rollback()
        raise


def get_draft_approval_history(
    db: Session,
    draft_id: str,
):
    draft = db.get(DraftReply, draft_id)

    if not draft:
        raise HTTPException(
            status_code=404,
            detail="Draft not found",
        )

    history = (
        db.query(
            Approval,
            User.name.label("reviewer_name"),
        )
        .outerjoin(
            User,
            User.user_id == Approval.reviewer_id,
        )
        .filter(
            Approval.draft_id == draft_id
        )
        .order_by(
            Approval.created_at.asc()
        )
        .all()
    )

    return [
        {
            "approval_id": approval.approval_id,
            "draft_id": approval.draft_id,
            "action_id": approval.action_id,
            "reviewer_id": approval.reviewer_id,
            "reviewer_name": reviewer_name,
            "decision": approval.decision,
            "reason": approval.reason,
            "created_at": approval.created_at,
        }
        for approval, reviewer_name in history
    ]

# Get drafts with optional status filter
def get_drafts(
    db: Session,
    status: str | None = None,
):
    query = db.query(DraftReply)

    if status == "pending":
        query = query.filter(
            DraftReply.status.in_([
                DraftReplyStatus.GENERATED,
                DraftReplyStatus.EDITED,
            ])
        )

    elif status:
        try:
            draft_status = DraftReplyStatus(status.lower())
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid draft status: {status}",
            )

        query = query.filter(
            DraftReply.status == draft_status
        )

    drafts = (
        query
        .order_by(DraftReply.created_at.desc())
        .all()
    )

    return {
        "total": len(drafts),
        "drafts": drafts,
    }
