from pydantic import Field

from app.schemas.common import ORMModel


class CategoryCreate(ORMModel):
    name: str = Field(min_length=1, max_length=100)


class CategoryUpdate(ORMModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)


class CategoryRead(ORMModel):
    id: int
    user_id: int
    name: str
