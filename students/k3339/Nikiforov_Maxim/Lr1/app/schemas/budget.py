from datetime import date
from decimal import Decimal

from pydantic import Field, model_validator

from app.schemas.common import ORMModel


class BudgetCreate(ORMModel):
    category_id: int
    limit_amount: Decimal = Field(gt=0)
    period_start: date
    period_end: date

    @model_validator(mode="after")
    def validate_period(self) -> "BudgetCreate":
        if self.period_end < self.period_start:
            raise ValueError("period_end must be on or after period_start")
        return self


class BudgetUpdate(ORMModel):
    limit_amount: Decimal | None = Field(default=None, gt=0)
    period_start: date | None = None
    period_end: date | None = None


class BudgetRead(ORMModel):
    id: int
    user_id: int
    category_id: int
    limit_amount: Decimal
    period_start: date
    period_end: date


class BudgetStatus(BudgetRead):
    category_name: str
    spent: Decimal
    remaining: Decimal
    exceeded: bool
