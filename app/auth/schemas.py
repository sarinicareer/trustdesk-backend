
from pydantic import BaseModel, EmailStr, Field


class CustomerLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class EmployeeLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_type: str


class LoginUserResponse(BaseModel):
    id: str
    name: str
    email: EmailStr
    role: str | None = None


class LoginResponse(BaseModel):
    user: LoginUserResponse
    token: TokenResponse

class CustomerRegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    email: EmailStr
    password: str = Field(min_length=12, max_length=72)
    country: str = Field(min_length=2, max_length=100)