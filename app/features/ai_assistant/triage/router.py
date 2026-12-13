
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.features.ai_assistant.triage.schemas import TriageResponse
from app.features.ai_assistant.triage.service import generate_triage

from app.features.customers.model import User
from app.auth.dependencies import require_access

router = APIRouter(
    prefix="/tickets",
    tags=["Ticket Triage"],
)


@router.post(
    "/{ticket_id}/triage",
    response_model=TriageResponse,
)
def triage_ticket(
    ticket_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access("support_agent")
    ),
):
    return generate_triage(
        db=db,
        ticket_id=ticket_id,
    )
