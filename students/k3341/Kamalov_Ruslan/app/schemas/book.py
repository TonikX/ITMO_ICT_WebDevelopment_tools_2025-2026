from pydantic import BaseModel, Field

from app.schemas.user import UserRead


class CategoryCreate(BaseModel):
    name: str
    description: str = ""


class CategoryRead(CategoryCreate):
    id: int


class TagCreate(BaseModel):
    name: str


class TagRead(TagCreate):
    id: int


class BookCreate(BaseModel):
    title: str
    author: str
    description: str = ""
    category_id: int
    tag_ids: list[int] = Field(default_factory=list)


class BookUpdate(BaseModel):
    title: str | None = None
    author: str | None = None
    description: str | None = None
    is_available: bool | None = None
    category_id: int | None = None
    tag_ids: list[int] | None = None


class BookRead(BaseModel):
    id: int
    title: str
    author: str
    description: str
    is_available: bool
    owner: UserRead
    category: CategoryRead
    tags: list[TagRead] = []


class BookTagLinkCreate(BaseModel):
    book_id: int
    tag_id: int
    relevance: int = Field(default=1, ge=1, le=5)
