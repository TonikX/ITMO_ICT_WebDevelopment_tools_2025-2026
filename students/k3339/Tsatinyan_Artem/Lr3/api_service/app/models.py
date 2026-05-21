from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


class UserBase(SQLModel):
    full_name: str
    city: str
    email: str = Field(index=True, sa_column_kwargs={"unique": True})
    bio: str = ""


class User(UserBase, table=True):
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    password_hash: str
    is_active: bool = True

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
    book_id: int = Field(foreign_key="books.id")
    condition: str
    is_available: bool = True
    notes: str = ""


class LibraryItem(LibraryItemBase, table=True):
    __tablename__ = "library_items"

    id: Optional[int] = Field(default=None, primary_key=True)
    owner_id: int = Field(foreign_key="users.id")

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
    requested_item_id: int = Field(foreign_key="library_items.id")
    offered_item_id: Optional[int] = Field(default=None, foreign_key="library_items.id")
    status: str = "pending"
    message: str = ""


class ExchangeRequest(ExchangeRequestBase, table=True):
    __tablename__ = "exchange_requests"

    id: Optional[int] = Field(default=None, primary_key=True)
    requester_id: int = Field(foreign_key="users.id")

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


class UserRegister(UserBase):
    password: str


class UserLogin(SQLModel):
    email: str
    password: str


class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


class AuthResponse(SQLModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserRead"


class ChangePassword(SQLModel):
    current_password: str
    new_password: str


class GenreCreate(GenreBase):
    pass


class BookCreate(BookBase):
    pass


class BookGenreLinkCreate(BookGenreLinkBase):
    pass


class LibraryItemCreate(SQLModel):
    book_id: int
    condition: str
    is_available: bool = True
    notes: str = ""


class ExchangeRequestCreate(SQLModel):
    requested_item_id: int
    offered_item_id: Optional[int] = None
    message: str = ""


class UserUpdate(SQLModel):
    full_name: Optional[str] = None
    city: Optional[str] = None
    email: Optional[str] = None
    bio: Optional[str] = None


class GenreUpdate(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None


class BookUpdate(SQLModel):
    title: Optional[str] = None
    author: Optional[str] = None
    description: Optional[str] = None


class LibraryItemUpdate(SQLModel):
    book_id: Optional[int] = None
    condition: Optional[str] = None
    is_available: Optional[bool] = None
    notes: Optional[str] = None


class ExchangeRequestUpdate(SQLModel):
    offered_item_id: Optional[int] = None
    status: Optional[str] = None
    message: Optional[str] = None


class UserRead(UserBase):
    id: int
    is_active: bool


class GenreRead(GenreBase):
    id: int


class BookRead(BookBase):
    id: int


class LibraryItemSummary(SQLModel):
    id: int
    condition: str
    is_available: bool
    notes: str
    book: Optional[BookRead] = None


class UserReadWithItems(UserRead):
    library_items: list[LibraryItemSummary] = Field(default_factory=list)


class GenreLinkRead(SQLModel):
    genre_id: int
    is_primary: bool
    genre: Optional[GenreRead] = None


class BookReadWithGenres(BookRead):
    genre_links: list[GenreLinkRead] = Field(default_factory=list)


class LibraryItemWithBookGenres(SQLModel):
    id: int
    condition: str
    is_available: bool
    notes: str
    owner_id: int
    book_id: int
    book: Optional[BookReadWithGenres] = None


class LibraryItemReadWithRelations(SQLModel):
    id: int
    condition: str
    is_available: bool
    notes: str
    owner_id: int
    book_id: int
    owner: Optional[UserRead] = None
    book: Optional[BookRead] = None


class ExchangeRequestRead(SQLModel):
    id: int
    requested_item_id: int
    offered_item_id: Optional[int] = None
    requester_id: int
    status: str
    message: str


class ExchangeRequestReadWithRelations(ExchangeRequestRead):
    requester: Optional[UserRead] = None
    requested_item: Optional[LibraryItemReadWithRelations] = None
    offered_item: Optional[LibraryItemReadWithRelations] = None


class UserLibraryProfileRead(UserRead):
    library_items: list[LibraryItemWithBookGenres] = Field(default_factory=list)


AuthResponse.model_rebuild()
