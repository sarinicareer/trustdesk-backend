
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.core.enums import CustomerTier
from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.core.enums import CustomerTier, UserRole


class CustomerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    email: EmailStr
    tier: CustomerTier
    country: str = Field(min_length=2, max_length=100)
    verified: bool = False
    tags: list[str] = Field(default_factory=list)


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    customer_id: str
    name: str
    email: EmailStr
    tier: CustomerTier
    country: str
    created_at: datetime
    verified: bool
    tags: list[str]
    is_active: bool


class CustomerListResponse(BaseModel):
    customers: list[CustomerResponse]
    total: int

class CustomerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    email: EmailStr
    tier: CustomerTier
    country: str = Field(min_length=2, max_length=100)
    verified: bool = False
    tags: list[str] = Field(default_factory=list)

class EmployeeCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    email: EmailStr
    password: str = Field(min_length=12, max_length=72)
    role: UserRole

class EmployeeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: str
    name: str
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime

class EmployeeListResponse(BaseModel):
    employees: list[EmployeeResponse]
    total: int