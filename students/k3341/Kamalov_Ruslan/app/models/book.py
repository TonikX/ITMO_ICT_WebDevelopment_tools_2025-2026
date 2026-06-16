from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel


class BookTagLink(SQLModel, table=True):
    book_id: Optional[int] = Field(default=None, foreign_key="book.id", primary_key=True)
    tag_id: Optional[int] = Field(default=None, foreign_key="tag.id", primary_key=True)
    relevance: int = Field(default=1, ge=1, le=5)


class Category(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    description: str = ""
    books: List["Book"] = Relationship(back_populates="category")


class Tag(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    books: List["Book"] = Relationship(back_populates="tags", link_model=BookTagLink)


class Book(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    author: str = Field(index=True)
    description: str = ""
    is_available: bool = True
    owner_id: int = Field(foreign_key="user.id")
    category_id: int = Field(foreign_key="category.id")
    owner: Optional["User"] = Relationship(back_populates="books")
    category: Optional[Category] = Relationship(back_populates="books")
    tags: List[Tag] = Relationship(back_populates="books", link_model=BookTagLink)
