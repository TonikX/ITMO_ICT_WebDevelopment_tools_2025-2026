from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import GoalStatus
from app.schemas.account import AccountRead


class SavingsGoalBase(BaseModel):
    account_id: int | None = None
    title: str = Field(min_length=1, max_length=160)
    target_amount_kopecks: int = Field(gt=0)
    current_amount_kopecks: int = Field(default=0, ge=0)
    due_date: date | None = None
    status: GoalStatus = GoalStatus.active


class SavingsGoalCreate(SavingsGoalBase):
    pass


class SavingsGoalUpdate(BaseModel):
    account_id: int | None = None
    title: str | None = Field(default=None, min_length=1, max_length=160)
    target_amount_kopecks: int | None = Field(default=None, gt=0)
    current_amount_kopecks: int | None = Field(default=None, ge=0)
    due_date: date | None = None
    status: GoalStatus | None = None


class SavingsGoalRead(SavingsGoalBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int


class SavingsGoalDetail(SavingsGoalRead):
    account: AccountRead | None
