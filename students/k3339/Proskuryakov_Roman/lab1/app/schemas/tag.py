from uuid import UUID

from pydantic import BaseModel, Field

from .base import ReadSchema


class TagCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class TagUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)


class TagRead(ReadSchema):
    id: UUID
    name: str
