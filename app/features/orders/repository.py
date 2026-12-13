from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.features.orders.model import Order
from app.core.enums import OrderStatus, PaymentStatus


class OrderRepository:

    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 20,
        status: OrderStatus | None = None,
        payment_status: PaymentStatus | None = None,
    ) -> tuple[list[Order], int]:

        statement = select(Order)
        count_statement = select(func.count()).select_from(Order)

        if status is not None:
            statement = statement.where(Order.status == status)
            count_statement = count_statement.where(Order.status == status)

        if payment_status is not None:
            statement = statement.where(
                Order.payment_status == payment_status
            )
            count_statement = count_statement.where(
                Order.payment_status == payment_status
            )

        statement = (
            statement
            .order_by(Order.placed_at.desc())
            .offset(skip)
            .limit(limit)
        )

        orders = list(db.scalars(statement).all())
        total = db.scalar(count_statement) or 0

        return orders, total

    @staticmethod
    def get_by_id(db: Session, order_id: str) -> Order | None:
        statement = select(Order).where(
            Order.order_id == order_id
        )
        return db.scalar(statement)

    @staticmethod
    def get_by_customer(
        db: Session,
        customer_id: str,
        skip: int = 0,
        limit: int = 20,
        status: OrderStatus | None = None,
        payment_status: PaymentStatus | None = None,
    ) -> tuple[list[Order], int]:

        statement = select(Order).where(
            Order.customer_id == customer_id
        )

        count_statement = (
            select(func.count())
            .select_from(Order)
            .where(Order.customer_id == customer_id)
        )

        if status is not None:
            statement = statement.where(Order.status == status)
            count_statement = count_statement.where(Order.status == status)

        if payment_status is not None:
            statement = statement.where(
                Order.payment_status == payment_status
            )
            count_statement = count_statement.where(
                Order.payment_status == payment_status
            )

        statement = (
            statement
            .order_by(Order.placed_at.desc())
            .offset(skip)
            .limit(limit)
        )

        orders = list(db.scalars(statement).all())
        total = db.scalar(count_statement) or 0

        return orders, total