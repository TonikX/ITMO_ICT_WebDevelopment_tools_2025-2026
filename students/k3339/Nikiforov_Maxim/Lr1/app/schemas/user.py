from datetime import datetime

from pydantic import EmailStr, Field

from app.schemas.account import AccountRead
from app.schemas.budget import BudgetRead
from app.schemas.common import ORMModel
from app.schemas.goal import GoalRead


class UserCreate(ORMModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(ORMModel):
    email: EmailStr
    password: str


class PasswordChange(ORMModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=128)


class Token(ORMModel):
    access_token: str
    token_type: str = "bearer"


class UserRead(ORMModel):
    id: int
    email: EmailStr
    username: str
    is_active: bool
    is_admin: bool
    created_at: datetime


class UserProfile(UserRead):
    accounts: list[AccountRead]
    budgets: list[BudgetRead]
    goals: list[GoalRead]
