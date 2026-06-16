from pydantic import EmailStr
from sqlmodel import SQLModel


class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(SQLModel):
    email: EmailStr
    password: str


class ChangePasswordRequest(SQLModel):
    email: EmailStr
    code: str
    new_password: str
