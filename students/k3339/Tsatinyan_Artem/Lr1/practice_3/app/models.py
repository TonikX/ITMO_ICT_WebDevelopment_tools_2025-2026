from enum import Enum
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


class BookCondition(str, Enum):
    excellent = "excellent"
    good = "good"
    acceptable = "acceptable"


class ExchangeStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    completed = "completed"


class UserBase(SQLModel):
    full_name: str
    city: str
    email: str


class User(UserBase, table=True):
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    library_items: list["LibraryItem"] = Relationship(back_populates="owner")
    sent_requests: list["ExchangeRequest"] = Relationship(
        back_populates="requester",
        sa_relationship_kwargs={"foreign_keys": "[ExchangeRequest.requester_id]"},
    )


class GenreBase(SQLModel):
    name: str
    description: str


class Genre(GenreBase, table=True):
    __tablename__ = "genres"

    id: Optional[int] = Field(default=None, primary_key=True)
    book_links: list["BookGenreLink"] = Relationship(back_populates="genre")


class BookBase(SQLModel):
    title: str
    author: str
    description: str = ""


class Book(BookBase, table=True):
    __tablename__ = "books"

    id: Optional[int] = Field(default=None, primary_key=True)
    library_items: list["LibraryItem"] = Relationship(back_populates="book")
    genre_links: list["BookGenreLink"] = Relationship(
        back_populates="book",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class BookGenreLinkBase(SQLModel):
    book_id: Optional[int] = Field(default=None, foreign_key="books.id", primary_key=True)
    genre_id: Optional[int] = Field(default=None, foreign_key="genres.id", primary_key=True)
    is_primary: bool = False


class BookGenreLink(BookGenreLinkBase, table=True):
    __tablename__ = "book_genre_links"

    book: Optional[Book] = Relationship(back_populates="genre_links")
    genre: Optional[Genre] = Relationship(back_populates="book_links")


class LibraryItemBase(SQLModel):
    owner_id: int = Field(foreign_key="users.id")
    book_id: int = Field(foreign_key="books.id")
    condition: BookCondition
    is_available: bool = True
    notes: str = ""


class LibraryItem(LibraryItemBase, table=True):
    __tablename__ = "library_items"

    id: Optional[int] = Field(default=None, primary_key=True)
    owner: Optional[User] = Relationship(back_populates="library_items")
    book: Optional[Book] = Relationship(back_populates="library_items")
    incoming_requests: list["ExchangeRequest"] = Relationship(
        back_populates="requested_item",
        sa_relationship_kwargs={
            "foreign_keys": "[ExchangeRequest.requested_item_id]",
            "cascade": "all, delete",
        },
    )
    offered_in_requests: list["ExchangeRequest"] = Relationship(
        back_populates="offered_item",
        sa_relationship_kwargs={"foreign_keys": "[ExchangeRequest.offered_item_id]"},
    )


class ExchangeRequestBase(SQLModel):
    requester_id: int = Field(foreign_key="users.id")
    requested_item_id: int = Field(foreign_key="library_items.id")
    offered_item_id: Optional[int] = Field(default=None, foreign_key="library_items.id")
    status: ExchangeStatus = ExchangeStatus.pending
    message: str = ""


class ExchangeRequest(ExchangeRequestBase, table=True):
    __tablename__ = "exchange_requests"

    id: Optional[int] = Field(default=None, primary_key=True)
    requester: Optional[User] = Relationship(
        back_populates="sent_requests",
        sa_relationship_kwargs={"foreign_keys": "[ExchangeRequest.requester_id]"},
    )
    requested_item: Optional[LibraryItem] = Relationship(
        back_populates="incoming_requests",
        sa_relationship_kwargs={"foreign_keys": "[ExchangeRequest.requested_item_id]"},
    )
    offered_item: Optional[LibraryItem] = Relationship(
        back_populates="offered_in_requests",
        sa_relationship_kwargs={"foreign_keys": "[ExchangeRequest.offered_item_id]"},
    )


class UserCreate(UserBase):
    pass


class GenreCreate(GenreBase):
    pass


class BookCreate(BookBase):
    pass


class BookGenreLinkCreate(BookGenreLinkBase):
    pass


class LibraryItemCreate(LibraryItemBase):
    pass


class ExchangeRequestCreate(ExchangeRequestBase):
    pass


class UserUpdate(SQLModel):
    full_name: Optional[str] = None
    city: Optional[str] = None
    email: Optional[str] = None


class GenreUpdate(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None


class BookUpdate(SQLModel):
    title: Optional[str] = None
    author: Optional[str] = None
    description: Optional[str] = None


class LibraryItemUpdate(SQLModel):
    owner_id: Optional[int] = None
    book_id: Optional[int] = None
    condition: Optional[BookCondition] = None
    is_available: Optional[bool] = None
    notes: Optional[str] = None


class ExchangeRequestUpdate(SQLModel):
    requester_id: Optional[int] = None
    requested_item_id: Optional[int] = None
    offered_item_id: Optional[int] = None
    status: Optional[ExchangeStatus] = None
    message: Optional[str] = None


class UserRead(UserBase):
    id: int


class GenreRead(GenreBase):
    id: int


class GenreLinkRead(SQLModel):
    genre_id: int
    is_primary: bool
    genre: Optional[GenreRead] = None


class BookRead(BookBase):
    id: int


class BookReadWithGenres(BookRead):
    genre_links: list[GenreLinkRead] = Field(default_factory=list)


class LibraryItemReadWithRelations(LibraryItemBase):
    id: int
    owner: Optional[UserRead] = None
    book: Optional[BookRead] = None


class ExchangeRequestRead(ExchangeRequestBase):
    id: int


class ExchangeRequestReadWithRelations(ExchangeRequestRead):
    requester: Optional[UserRead] = None
    requested_item: Optional[LibraryItemReadWithRelations] = None
    offered_item: Optional[LibraryItemReadWithRelations] = None
