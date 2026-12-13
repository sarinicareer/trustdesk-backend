
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy.orm import Session

from app.auth.security import hash_password
from app.features.customers.repository import CustomerRepository
from app.features.customers.schemas import CustomerCreate, EmployeeCreate
from app.features.customers.model import Customer, User
from app.core.enums import CustomerTier, UserRole


class CustomerService:

    @staticmethod
    def create_customer(
        db: Session,
        data: CustomerCreate
    ) -> Customer:

        email = str(data.email).lower()

        existing_customer = CustomerRepository.get_by_email(
            db, email
        )

        if existing_customer:
            raise ValueError("Customer with this email already exists")

        customer = Customer(
            customer_id=f"cus_{uuid4().hex[:12]}",
            name=data.name,
            email=email,
            tier=data.tier,
            country=data.country,
            created_at=datetime.now(timezone.utc),
            verified=data.verified,
            tags=data.tags,
        )

        return CustomerRepository.create(db, customer)

    @staticmethod
    def get_customer(
        db: Session,
        customer_id: str
    ) -> Customer:

        customer = CustomerRepository.get_by_id(
            db, customer_id
        )

        if not customer:
            raise LookupError("Customer not found")

        return customer

    @staticmethod
    def get_customers(
        db: Session,
        skip: int = 0,
        limit: int = 20,
        tier: CustomerTier | None = None,
    ):
        return CustomerRepository.get_all(
            db=db,
            skip=skip,
            limit=limit,
            tier=tier,
        )

    @staticmethod
    def create_employee(
        db: Session,
        data: EmployeeCreate
    ) -> User:

        email = str(data.email).lower()

        # Bcrypt supports a maximum of 72 UTF-8 bytes
        if len(data.password.encode("utf-8")) > 72:
            raise ValueError(
                "Password must not exceed 72 UTF-8 bytes"
            )

        # Admin accounts must be created through initial setup
        if data.role == UserRole.ADMIN:
            raise ValueError(
                "Admin accounts must be provisioned separately"
            )

        existing_employee = CustomerRepository.get_user_by_email(
            db, email
        )

        if existing_employee:
            raise ValueError(
                "Employee with this email already exists"
            )

        employee = User(
            user_id=f"emp_{uuid4().hex[:12]}",
            name=data.name,
            email=email,
            password_hash=hash_password(data.password),
            role=data.role,
            is_active=True,
            created_at=datetime.now(timezone.utc),
        )

        return CustomerRepository.create_user(db, employee)

    @staticmethod
    def get_employees(
        db: Session,
        skip: int = 0,
        limit: int = 20,
    ):
        return CustomerRepository.get_all_users(
            db=db,
            skip=skip,
            limit=limit,
        )