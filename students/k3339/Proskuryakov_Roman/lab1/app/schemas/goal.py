from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field

from .base import ReadSchema


class GoalCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    target_amount: float = Field(gt=0)
    current_amount: float = Field(default=0.0, ge=0)
    deadline: date | None = None


class GoalUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    target_amount: float | None = Field(default=None, gt=0)
    current_amount: float | None = Field(default=None, ge=0)
    deadline: date | None = None


class GoalRead(ReadSchema):
    id: UUID
    name: str
    target_amount: float
    current_amount: float
    deadline: date | None
    created_at: datetime
    user_id: UUID
