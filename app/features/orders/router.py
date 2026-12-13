
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.features.orders.schemas import (
    OrderResponse,
    OrderListResponse,
)
from app.features.orders.service import OrderService
from app.features.customers.model import Customer, User
from app.core.enums import OrderStatus, PaymentStatus

from app.auth.dependencies import require_access


router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
)


# --------------------------------------------------
# GET ALL ORDERS - EMPLOYEES ONLY
# --------------------------------------------------

@router.get(
    "",
    response_model=OrderListResponse,
)
def get_all_orders(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    status: OrderStatus | None = Query(default=None),
    payment_status: PaymentStatus | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_access(
            "support_agent",
            "support_manager",
            "admin",
        )
    ),
):
    orders, total = OrderService.get_all_orders(
        db=db,
        skip=skip,
        limit=limit,
        status=status,
        payment_status=payment_status,
    )

    return {
        "orders": orders,
        "total": total,
    }


# --------------------------------------------------
# GET ORDER BY ID
# Customer: Own order only
# Employee: Any order
# --------------------------------------------------

@router.get(
    "/{order_id}",
    response_model=OrderResponse,
)
def get_order(
    order_id: str,
    current_user: Customer | User = Depends(
        require_access(
            "customer",
            "support_agent",
            "support_manager",
            "admin",
        )
    ),
    db: Session = Depends(get_db),
):
    try:
        order = OrderService.get_order(db, order_id)

        # Customer can access only their own order
        if isinstance(current_user, Customer):
            if order.customer_id != current_user.customer_id:
                raise HTTPException(
                    status_code=403,
                    detail="You can only access your own orders",
                )

        return order

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )


# --------------------------------------------------
# GET ORDERS BY CUSTOMER ID
# Customer: Own orders only
# Employee: Any customer's orders
# --------------------------------------------------

@router.get(
    "/customer/{customer_id}",
    response_model=OrderListResponse,
)
def get_customer_orders(
    customer_id: str,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    status: OrderStatus | None = Query(default=None),
    payment_status: PaymentStatus | None = Query(default=None),
    current_user: Customer | User = Depends(
        require_access(
            "customer",
            "support_agent",
            "support_manager",
            "admin",
        )
    ),
    db: Session = Depends(get_db),
):
    # Customer can access only their own orders
    if isinstance(current_user, Customer):
        if current_user.customer_id != customer_id:
            raise HTTPException(
                status_code=403,
                detail="You can only access your own orders",
            )

    try:
        orders, total = OrderService.get_customer_orders(
            db=db,
            customer_id=customer_id,
            skip=skip,
            limit=limit,
            status=status,
            payment_status=payment_status,
        )

        return {
            "orders": orders,
            "total": total,
        }

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )
