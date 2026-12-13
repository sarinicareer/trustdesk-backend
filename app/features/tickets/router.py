
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.features.tickets.schemas import (
    TicketContextResponse,
    TicketCreate,
    TicketResponse,
    TicketListResponse,
)

from app.features.tickets.service import TicketService

from app.features.customers.model import Customer, User
from app.auth.dependencies import require_access


router = APIRouter(
    prefix="/tickets",
    tags=["Tickets"],
)


# ---------------------------------
# Create ticket
# Customer can create only for themselves
# Employees can create for any customer
# ---------------------------------

@router.post(
    "",
    response_model=TicketResponse,
    status_code=201,
)
def create_ticket(
    data: TicketCreate,
    db: Session = Depends(get_db),
    current_user: Customer | User = Depends(
        require_access(
            "customer",
            "support_agent",
            "support_manager",
            "admin",
        )
    ),
):
    if isinstance(current_user, Customer):
        if data.customer_id != current_user.customer_id:
            raise HTTPException(
                status_code=403,
                detail="You can only create tickets for your own account",
            )

    try:
        return TicketService.create_ticket(db, data)

    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ---------------------------------
# List tickets
# Customer sees only their own tickets
# Employees can list all tickets
# ---------------------------------

@router.get(
    "",
    response_model=TicketListResponse,
)
def get_tickets(
    customer_id: str | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: Customer | User = Depends(
        require_access(
            "customer",
            "support_agent",
            "support_manager",
            "admin",
        )
    ),
):
    if isinstance(current_user, Customer):
        customer_id = current_user.customer_id

    try:
        tickets, total = TicketService.get_tickets(
            db,
            customer_id,
            skip,
            limit,
        )

        return {
            "tickets": tickets,
            "total": total,
        }

    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ---------------------------------
# Get customer and order context for a ticket
# Customers can access only their own context
# Employees can access context for any ticket
# ---------------------------------

@router.get(
    "/{ticket_id}/context",
    response_model=TicketContextResponse,
)
def get_ticket_context(
    ticket_id: str,
    db: Session = Depends(get_db),
    current_user: Customer | User = Depends(
        require_access(
            "customer",
            "support_agent",
            "support_manager",
            "admin",
        )
    ),
):
    try:
        context = TicketService.get_ticket_context(
            db=db,
            ticket_id=ticket_id,
        )

        if isinstance(current_user, Customer):
            if context["customer"].customer_id != current_user.customer_id:
                raise HTTPException(
                    status_code=403,
                    detail="You can only access your own ticket context",
                )

        return context

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )
        
# ---------------------------------
# Get single ticket
# Customer can view only their own ticket
# Employees can view any ticket
# ---------------------------------

@router.get(
    "/{ticket_id}",
    response_model=TicketResponse,
)
def get_ticket(
    ticket_id: str,
    db: Session = Depends(get_db),
    current_user: Customer | User = Depends(
        require_access(
            "customer",
            "support_agent",
            "support_manager",
            "admin",
        )
    ),
):
    try:
        ticket = TicketService.get_ticket(db, ticket_id)

        if isinstance(current_user, Customer):
            if ticket.customer_id != current_user.customer_id:
                raise HTTPException(
                    status_code=403,
                    detail="You can only access your own tickets",
                )

        return ticket

    except LookupError as e:
        raise HTTPException(status_code=404, detail=str(e))

# ---------------------------------
# Get customer and order context for a ticket
# Customers can access only their own context
# Employees can access context for any ticket
# ---------------------------------

@router.get(
    "/{ticket_id}/context",
    response_model=TicketContextResponse,
)
def get_ticket_context(
    ticket_id: str,
    db: Session = Depends(get_db),
    current_user: Customer | User = Depends(
        require_access(
            "customer",
            "support_agent",
            "support_manager",
            "admin",
        )
    ),
):
    try:
        context = TicketService.get_ticket_context(
            db=db,
            ticket_id=ticket_id,
        )

        if isinstance(current_user, Customer):
            if context["customer"].customer_id != current_user.customer_id:
                raise HTTPException(
                    status_code=403,
                    detail="You can only access your own ticket context",
                )

        return context

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )