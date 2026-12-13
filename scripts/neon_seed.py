
import json
from datetime import datetime, date, time, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.database.session import SessionLocal

from app.features.customers.model import Customer
from app.features.orders.model import Order
from app.features.tickets.model import Ticket

from app.core.enums import (
    CustomerTier,
    OrderStatus,
    PaymentStatus,
    TicketChannel,
    TicketStatus,
    TicketCategory,
    TicketPriority,
    TicketSentiment,
)


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(filename: str):
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def parse_datetime(value):
    if value is None:
        return None

    if isinstance(value, datetime):
        result = value
    else:
        # Supports ISO timestamps and date-only strings.
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))

    # Ensure date-only / timezone-naive values are timezone-aware.
    if result.tzinfo is None:
        result = result.replace(tzinfo=timezone.utc)

    return result


def convert_enum(value, enum_class):
    if value is None:
        return None

    if isinstance(value, enum_class):
        return value

    return enum_class(value)


def seed_customers(session: Session):
    customers = load_json("customers.json")
    inserted = 0

    for data in customers:
        customer_id = data["customer_id"]

        if session.get(Customer, customer_id):
            continue

        data["tier"] = convert_enum(data["tier"], CustomerTier)
        data["created_at"] = parse_datetime(data["created_at"])

        session.add(Customer(**data))
        inserted += 1

    session.flush()
    print(f"Customers inserted: {inserted}")


def seed_orders(session: Session):
    orders = load_json("orders.json")
    inserted = 0

    for data in orders:
        order_id = data["order_id"]

        if session.get(Order, order_id):
            continue

        data["status"] = convert_enum(data["status"], OrderStatus)
        data["payment_status"] = convert_enum(
            data["payment_status"], PaymentStatus
        )

        data["placed_at"] = parse_datetime(data["placed_at"])
        data["delivered_at"] = parse_datetime(data.get("delivered_at"))
        data["eligible_return_until"] = parse_datetime(
            data.get("eligible_return_until")
        )

        session.add(Order(**data))
        inserted += 1

    session.flush()
    print(f"Orders inserted: {inserted}")


def seed_tickets(session: Session):
    tickets = load_json("tickets.json")
    inserted = 0

    for data in tickets:
        ticket_id = data["ticket_id"]

        if session.get(Ticket, ticket_id):
            continue

        data["channel"] = convert_enum(data["channel"], TicketChannel)
        data["status"] = convert_enum(data["status"], TicketStatus)

        data["created_at"] = parse_datetime(data["created_at"])

        data["expected_category"] = convert_enum(
            data.get("expected_category"), TicketCategory
        )
        data["expected_priority"] = convert_enum(
            data.get("expected_priority"), TicketPriority
        )
        data["expected_sentiment"] = convert_enum(
            data.get("expected_sentiment"), TicketSentiment
        )

        session.add(Ticket(**data))
        inserted += 1

    session.flush()
    print(f"Tickets inserted: {inserted}")


def seed_database():
    with SessionLocal() as session:
        try:
            seed_customers(session)
            seed_orders(session)
            seed_tickets(session)

            session.commit()
            print("\nSeed data inserted successfully!")

        except Exception:
            session.rollback()
            print("\nSeeding failed. Transaction rolled back.")
            raise


if __name__ == "__main__":
    seed_database()
