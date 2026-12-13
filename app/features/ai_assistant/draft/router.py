
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.features.ai_assistant.draft.schemas import (
    DraftGenerateResponse,
    DraftSendResponse,
)

from app.features.ai_assistant.draft.service import (
    generate_draft,
    send_draft,
)

from app.features.customers.model import User
from app.auth.dependencies import require_access


router = APIRouter(
    prefix="/tickets",
    tags=["Draft Replies"],
)


# Generate draft - Support agent only
@router.post(
    "/{ticket_id}/draft",
    response_model=DraftGenerateResponse,
)
def generate_ticket_draft(
    ticket_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent")
    ),
):
    return generate_draft(
        db=db,
        ticket_id=ticket_id,
    )


# Send approved draft - Support manager or admin
@router.post(
    "/drafts/{draft_id}/send",
    response_model=DraftSendResponse,
)
def send_approved_draft(
    draft_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent")
    ),
):
    return send_draft(
        db=db,
        draft_id=draft_id,
    )
