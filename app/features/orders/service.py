from sqlalchemy.orm import Session

from app.features.orders.repository import OrderRepository
from app.features.customers.repository import CustomerRepository
from app.core.enums import OrderStatus, PaymentStatus


class OrderService:

    @staticmethod
    def get_order(db: Session, order_id: str):
        order = OrderRepository.get_by_id(db, order_id)

        if not order:
            raise LookupError("Order not found")

        return order

    @staticmethod
    def get_all_orders(
        db: Session,
        skip: int = 0,
        limit: int = 20,
        status: OrderStatus | None = None,
        payment_status: PaymentStatus | None = None,
    ):
        return OrderRepository.get_all(
            db=db,
            skip=skip,
            limit=limit,
            status=status,
            payment_status=payment_status,
        )

    @staticmethod
    def get_customer_orders(
        db: Session,
        customer_id: str,
        skip: int = 0,
        limit: int = 20,
        status: OrderStatus | None = None,
        payment_status: PaymentStatus | None = None,
    ):
        customer = CustomerRepository.get_by_id(db, customer_id)

        if not customer:
            raise LookupError("Customer not found")

        return OrderRepository.get_by_customer(
            db=db,
            customer_id=customer_id,
            skip=skip,
            limit=limit,
            status=status,
            payment_status=payment_status,
        )