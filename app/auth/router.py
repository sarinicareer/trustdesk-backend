
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.auth.schemas import (
    CustomerLoginRequest,
    EmployeeLoginRequest,
    LoginResponse,
)
from app.auth.service import (
    authenticate_customer,
    authenticate_employee,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/customer/login", response_model=LoginResponse)
def customer_login(
    login_data: CustomerLoginRequest,
    db: Session = Depends(get_db),
):
    return authenticate_customer(db, login_data)


@router.post("/employee/login", response_model=LoginResponse)
def employee_login(
    login_data: EmployeeLoginRequest,
    db: Session = Depends(get_db),
):
    return authenticate_employee(db, login_data)
