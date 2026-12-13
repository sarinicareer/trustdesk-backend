
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.features.customers.schemas import (
    CustomerCreate,
    CustomerResponse,
    CustomerListResponse,
    EmployeeCreate,
    EmployeeResponse,
    EmployeeListResponse
)
from app.features.customers.service import CustomerService
from app.features.customers.model import Customer, User
from app.core.enums import CustomerTier
from app.auth.dependencies import require_access



# Customer router
router = APIRouter(
    prefix="/customers",
    tags=["Customers"],
)


# Employee router
employee_router = APIRouter(
    prefix="/users",
    tags=["Employee Management"],
)


# ---------------- CUSTOMER ENDPOINTS ----------------


# Admin only: Create customer
@router.post(
    "",
    response_model=CustomerResponse,
    status_code=201,
)
def create_customer(
    data: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_access("admin")),
):
    try:
        return CustomerService.create_customer(db, data)

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        )


# Admin only: Get all customers
@router.get(
    "",
    response_model=CustomerListResponse,
)
def get_customers(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    tier: CustomerTier | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_access("admin")),
):
    customers, total = CustomerService.get_customers(
        db=db,
        skip=skip,
        limit=limit,
        tier=tier,
    )

    return {
        "customers": customers,
        "total": total,
    }


# Admin or the customer themselves: Get customer by ID
@router.get(
    "/{customer_id}",
    response_model=CustomerResponse,
)
def get_customer(
    customer_id: str,
    db: Session = Depends(get_db),
    current_user: Customer | User = Depends(
        require_access("customer", "admin")
    ),
):

    # Customer can access only their own profile
    if isinstance(current_user, Customer):

        if current_user.customer_id != customer_id:
            raise HTTPException(
                status_code=403,
                detail="You can only access your own customer profile",
            )

    # Admin can access any customer profile
    try:
        return CustomerService.get_customer(
            db=db,
            customer_id=customer_id,
        )

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )


# ---------------- EMPLOYEE ENDPOINTS ----------------

# Admin only: Create employee
@employee_router.post(
    "/employees",
    response_model=EmployeeResponse,
    status_code=201,
)
def create_employee(
    data: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_access("admin")),
):
    try:
        return CustomerService.create_employee(db, data)

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        )

# Admin only: Get all employees
@employee_router.get(
    "/employees",
    response_model=EmployeeListResponse,
)
def get_employees(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_access("admin")),
):
    employees, total = CustomerService.get_employees(
        db=db,
        skip=skip,
        limit=limit,
    )

    return {
        "employees": employees,
        "total": total,
    }