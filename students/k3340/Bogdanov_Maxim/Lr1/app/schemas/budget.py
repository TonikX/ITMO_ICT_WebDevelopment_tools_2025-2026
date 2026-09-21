from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.category import CategoryRead


class BudgetBase(BaseModel):
    category_id: int
    period_start: date
    limit_amount_kopecks: int = Field(gt=0)


class BudgetCreate(BudgetBase):
    pass


class BudgetUpdate(BaseModel):
    category_id: int | None = None
    period_start: date | None = None
    limit_amount_kopecks: int | None = Field(default=None, gt=0)


class BudgetRead(BudgetBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int


class BudgetDetail(BudgetRead):
    category: CategoryRead
