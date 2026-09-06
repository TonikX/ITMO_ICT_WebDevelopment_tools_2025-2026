from datetime import date
from decimal import Decimal

from pydantic import Field

from app.schemas.common import ORMModel


class GoalCreate(ORMModel):
    name: str = Field(min_length=1, max_length=150)
    target_amount: Decimal = Field(gt=0)
    current_amount: Decimal = Field(default=Decimal("0"), ge=0)
    deadline: date | None = None


class GoalUpdate(ORMModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    target_amount: Decimal | None = Field(default=None, gt=0)
    current_amount: Decimal | None = Field(default=None, ge=0)
    deadline: date | None = None


class GoalRead(ORMModel):
    id: int
    user_id: int
    name: str
    target_amount: Decimal
    current_amount: Decimal
    deadline: date | None
