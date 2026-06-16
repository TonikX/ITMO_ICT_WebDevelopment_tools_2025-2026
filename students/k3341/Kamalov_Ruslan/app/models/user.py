from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    username: str = Field(index=True, unique=True)
    password_hash: str
    is_active: bool = True
    profile: Optional["Profile"] = Relationship(back_populates="user")
    books: List["Book"] = Relationship(back_populates="owner")


class Profile(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    full_name: str
    city: str
    bio: str = ""
    user_id: int = Field(foreign_key="user.id", unique=True)
    user: Optional[User] = Relationship(back_populates="profile")
