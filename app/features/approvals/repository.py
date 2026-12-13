
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.features.approvals.model import Approval


def create_approval(db: Session, approval: Approval) -> Approval:
    db.add(approval)
    db.flush()
    return approval


def get_approval_by_id(
    db: Session,
    approval_id: str,
) -> Approval | None:
    return db.get(Approval, approval_id)


def get_approvals_by_draft(
    db: Session,
    draft_id: str,
) -> list[Approval]:
    statement = (
        select(Approval)
        .where(Approval.draft_id == draft_id)
        .order_by(Approval.created_at.desc())
    )

    return list(db.scalars(statement).all())
