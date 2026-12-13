
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.features.customers.model import Customer, User
from app.core.enums import CustomerTier

class CustomerRepository:

    @staticmethod
    def create(db: Session, customer: Customer) -> Customer:
        db.add(customer)
        db.commit()
        db.refresh(customer)
        return customer

    @staticmethod
    def get_by_id(db: Session, customer_id: str) -> Customer | None:
        statement = select(Customer).where(
            Customer.customer_id == customer_id
        )
        return db.scalar(statement)

    @staticmethod
    def get_by_email(db: Session, email: str) -> Customer | None:
        statement = select(Customer).where(
            func.lower(Customer.email) == email.lower()
        )
        return db.scalar(statement)

    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 20,
        tier: CustomerTier | None = None,
    ):
        statement = select(Customer)
        count_statement = select(func.count()).select_from(Customer)

        if tier is not None:
            statement = statement.where(Customer.tier == tier)
            count_statement = count_statement.where(
                Customer.tier == tier
            )

        statement = (
            statement
            .order_by(Customer.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        customers = list(db.scalars(statement).all())
        total = db.scalar(count_statement) or 0

        return customers, total

    # ---------------- EMPLOYEE OPERATIONS ----------------

    @staticmethod
    def create_user(db: Session, user: User) -> User:
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> User | None:
        statement = select(User).where(
            func.lower(User.email) == email.lower()
        )
        return db.scalar(statement)

    @staticmethod
    def get_all_users(
        db: Session,
        skip: int = 0,
        limit: int = 20,
    ):
        statement = (
            select(User)
            .order_by(User.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        count_statement = select(func.count()).select_from(User)

        employees = list(db.scalars(statement).all())
        total = db.scalar(count_statement) or 0

        return employees, total
