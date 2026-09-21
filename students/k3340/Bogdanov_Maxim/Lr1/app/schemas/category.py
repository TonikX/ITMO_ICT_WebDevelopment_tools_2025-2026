from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import CategoryType


class CategoryBase(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    type: CategoryType
    parent_id: int | None = None


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    type: CategoryType | None = None
    parent_id: int | None = None


class CategoryRead(CategoryBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int


class CategoryWithChildren(CategoryRead):
    children: list[CategoryRead] = Field(default_factory=list)
