from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from ..models.enums import PeriodType
from .base import ReadSchema
from .category import CategoryRead


class BudgetCreate(BaseModel):
    limit_amount: float = Field(gt=0)
    period: PeriodType
    category_id: UUID


class BudgetUpdate(BaseModel):
    limit_amount: float | None = Field(default=None, gt=0)
    period: PeriodType | None = None
    category_id: UUID | None = None


class BudgetRead(ReadSchema):
    id: UUID
    limit_amount: float
    period: PeriodType
    created_at: datetime
    user_id: UUID
    category: CategoryRead
