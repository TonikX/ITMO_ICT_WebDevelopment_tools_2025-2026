from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


def _bcrypt_password(password: str) -> str:
    if len(password.encode("utf-8")) > 72:
        raise ValueError("Password too long")
    return password


class UserCreate(BaseModel):
    login: str = Field(min_length=1, max_length=64)
    email: EmailStr
    password: str = Field(min_length=1)

    _password_ok = field_validator("password")(_bcrypt_password)


class UserPublic(BaseModel):
    id: int
    login: str
    email: str
    tasks: List["TaskPublic"] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginBody(BaseModel):
    login: str
    password: str

    _password_ok = field_validator("password")(_bcrypt_password)


class PasswordChange(BaseModel):
    old_password: str
    new_password: str = Field(min_length=1)

    _old_ok = field_validator("old_password")(_bcrypt_password)
    _new_ok = field_validator("new_password")(_bcrypt_password)


class TagCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)


class TagPublic(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class TagUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=64)


class TaskTagNested(BaseModel):
    tag: TagPublic
    linked_at: datetime

    model_config = {"from_attributes": True}


class TimeEntryPublic(BaseModel):
    id: int
    minutes: int
    recorded_at: datetime

    model_config = {"from_attributes": True}


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    deadline: Optional[datetime] = None
    priority: int = Field(default=1, ge=1, le=5)
    tag_ids: List[int] = Field(default_factory=list)


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    deadline: Optional[datetime] = None
    priority: Optional[int] = Field(default=None, ge=1, le=5)
    tag_ids: Optional[List[int]] = None


class TaskPublic(BaseModel):
    id: int
    title: str
    description: Optional[str]
    deadline: Optional[datetime]
    priority: Optional[int]
    tags: List[TaskTagNested]
    time_entries: List[TimeEntryPublic]

    model_config = {"from_attributes": True}


class TimeAdd(BaseModel):
    minutes: int = Field(gt=0)


class ParseRequest(BaseModel):
    url: str = Field(min_length=1)


class TaskTimeSummary(BaseModel):
    task_id: int
    title: str
    total_minutes: int


class TaskDeadlineNear(BaseModel):
    id: int
    title: str
    deadline: datetime
    priority: Optional[int]


UserPublic.model_rebuild()
