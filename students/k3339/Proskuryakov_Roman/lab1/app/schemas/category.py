from uuid import UUID

from pydantic import BaseModel, Field

from ..models.enums import TransactionType
from .base import ReadSchema


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    type: TransactionType


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    type: TransactionType | None = None


class CategoryRead(ReadSchema):
    id: UUID
    name: str
    type: TransactionType
