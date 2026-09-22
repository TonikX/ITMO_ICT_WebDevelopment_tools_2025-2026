from datetime import date as date_type
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from .base import ReadSchema
from .category import CategoryRead
from .tag import TagRead


class TransactionCreate(BaseModel):
    amount: float = Field(gt=0)
    description: str | None = None
    date: date_type
    category_id: UUID
    tag_ids: list[UUID] = Field(default_factory=list)


class TransactionUpdate(BaseModel):
    amount: float | None = Field(default=None, gt=0)
    description: str | None = None
    date: date_type | None = None
    category_id: UUID | None = None
    tag_ids: list[UUID] | None = None


class TransactionRead(ReadSchema):
    """Ответ с вложенными объектами: категория (one-to-many) и теги (many-to-many)."""

    id: UUID
    amount: float
    description: str | None
    date: date_type
    created_at: datetime
    user_id: UUID
    category: CategoryRead
    tags: list[TagRead] = Field(default_factory=list)
