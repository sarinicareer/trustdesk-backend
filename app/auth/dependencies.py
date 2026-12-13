
from typing import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.security import decode_access_token
from app.database.session import get_db
from app.features.customers.model import Customer, User
from app.core.enums import UserRole


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/employee/login"
)


def get_token_payload(token: str = Depends(oauth2_scheme)):
    try:
        payload = decode_access_token(token)

        subject = payload.get("sub")
        user_type = payload.get("user_type")

        if not subject or user_type not in ["customer", "employee"]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token",
            )

        return payload

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_customer(
    payload: dict = Depends(get_token_payload),
    db: Session = Depends(get_db),
) -> Customer:

    if payload["user_type"] != "customer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Customer access required",
        )

    customer = db.scalar(
        select(Customer).where(
            Customer.customer_id == payload["sub"]
        )
    )

    if not customer or not customer.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Customer account not found or inactive",
        )

    return customer


def get_current_employee(
    payload: dict = Depends(get_token_payload),
    db: Session = Depends(get_db),
) -> User:

    if payload["user_type"] != "employee":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Employee access required",
        )

    employee = db.scalar(
        select(User).where(User.user_id == payload["sub"])
    )

    if not employee or not employee.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Employee account not found or inactive",
        )

    return employee


# Common authorization dependency
def require_access(*allowed_users: str) -> Callable:

    def access_checker(
        payload: dict = Depends(get_token_payload),
        db: Session = Depends(get_db),
    ):

        user_type = payload["user_type"]

        # Customer authentication and authorization
        if user_type == "customer":

            if "customer" not in allowed_users:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You do not have permission to access this resource",
                )

            customer = db.scalar(
                select(Customer).where(
                    Customer.customer_id == payload["sub"]
                )
            )

            if not customer or not customer.is_active:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Customer account not found or inactive",
                )

            return customer

        # Employee authentication and authorization
        if user_type == "employee":

            employee = db.scalar(
                select(User).where(
                    User.user_id == payload["sub"]
                )
            )

            if not employee or not employee.is_active:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Employee account not found or inactive",
                )

            allowed_roles = {
                role.value if isinstance(role, UserRole) else role
                for role in allowed_users
            }

            if (
                "employee" in allowed_roles
                or employee.role.value in allowed_roles
            ):
                return employee

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource",
            )

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    return access_checker


# Retained for backward compatibility.
# We can remove this after migrating all existing usages.
def require_roles(*allowed_roles: UserRole) -> Callable:

    def role_checker(
        employee: User = Depends(get_current_employee),
    ) -> User:

        if employee.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action",
            )

        return employee

    return role_checker
