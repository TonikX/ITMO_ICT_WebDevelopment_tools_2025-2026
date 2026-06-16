from datetime import datetime

from pydantic import EmailStr
from sqlmodel import SQLModel


class UserBase(SQLModel):
    email: EmailStr
    full_name: str
    bio: str | None = None
    skills: str | None = None
    experience: str | None = None
    preferences: str | None = None


class UserCreate(UserBase):
    password: str


class UserUpdate(SQLModel):
    full_name: str | None = None
    bio: str | None = None
    skills: str | None = None
    experience: str | None = None
    preferences: str | None = None


class UserRead(UserBase):
    id: int
    created_at: datetime
