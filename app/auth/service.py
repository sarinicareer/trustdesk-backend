
import secrets

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.security import (
    create_access_token,
    verify_password,
)
from app.auth.schemas import (
    CustomerLoginRequest,
    EmployeeLoginRequest,
    LoginResponse,
    LoginUserResponse,
    TokenResponse,
)
from app.features.customers.model import Customer, User


def authenticate_customer(
    db: Session,
    login_data: CustomerLoginRequest,
) -> LoginResponse:

    customer = db.scalar(
        select(Customer).where(Customer.email == login_data.email)
    )

    if (
        not customer
        or not customer.password_hash
        or not verify_password(login_data.password, customer.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not customer.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is inactive",
        )

    token = create_access_token(
        subject=customer.customer_id,
        user_type="customer",
    )

    return LoginResponse(
        user=LoginUserResponse(
            id=customer.customer_id,
            name=customer.name,
            email=customer.email,
        ),
        token=TokenResponse(
            access_token=token,
            user_type="customer",
        ),
    )


def authenticate_employee(
    db: Session,
    login_data: EmployeeLoginRequest,
) -> LoginResponse:

    employee = db.scalar(
        select(User).where(User.email == login_data.email)
    )

    if (
        not employee
        or not verify_password(login_data.password, employee.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not employee.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is inactive",
        )

    token = create_access_token(
        subject=employee.user_id,
        user_type="employee",
    )

    return LoginResponse(
        user=LoginUserResponse(
            id=employee.user_id,
            name=employee.name,
            email=employee.email,
            role=employee.role.value,
        ),
        token=TokenResponse(
            access_token=token,
            user_type="employee",
        ),
    )
