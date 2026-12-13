
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.features.tickets.model import Ticket


class TicketRepository:


    @staticmethod
    def create(db: Session, ticket: Ticket) -> Ticket:
        try:
            db.add(ticket)
            db.commit()
            db.refresh(ticket)
            return ticket
        except Exception:
            db.rollback()
            raise


    @staticmethod
    def get_by_id(db: Session, ticket_id: str) -> Ticket | None:
        statement = select(Ticket).where(
            Ticket.ticket_id == ticket_id
        )
        return db.scalar(statement)

    @staticmethod
    def get_all(
        db: Session,
        customer_id: str | None = None,
        skip: int = 0,
        limit: int = 20,
    ):
        statement = select(Ticket)

        if customer_id:
            statement = statement.where(
                Ticket.customer_id == customer_id
            )

        statement = (
            statement
            .order_by(Ticket.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        tickets = list(db.scalars(statement).all())

        count_statement = select(func.count()).select_from(Ticket)

        if customer_id:
            count_statement = count_statement.where(
                Ticket.customer_id == customer_id
            )

        total = db.scalar(count_statement) or 0

        return tickets, total
