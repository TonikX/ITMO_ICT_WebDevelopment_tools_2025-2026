from enum import Enum
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


class TransactionType(str, Enum):
    income = "income"
    expense = "expense"


# ---------- Ассоциативная сущность (many-to-many + доп. поле) ----------
class TransactionTagLink(SQLModel, table=True):
    transaction_id: Optional[int] = Field(
        default=None, foreign_key="transaction.id", primary_key=True
    )
    tag_id: Optional[int] = Field(
        default=None, foreign_key="tag.id", primary_key=True
    )
    importance_level: int = Field(default=1)


# ---------- Таблицы ----------
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True)
    email: str

    categories: list["Category"] = Relationship(back_populates="user")
    transactions: list["Transaction"] = Relationship(back_populates="user")


class Category(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    user_id: Optional[int] = Field(default=None, foreign_key="user.id")

    user: Optional[User] = Relationship(back_populates="categories")
    transactions: list["Transaction"] = Relationship(back_populates="category")


class Tag(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str

    transactions: list["Transaction"] = Relationship(
        back_populates="tags", link_model=TransactionTagLink
    )


class Transaction(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    amount: float
    transaction_type: TransactionType
    category_id: Optional[int] = Field(default=None, foreign_key="category.id")
    user_id: Optional[int] = Field(default=None, foreign_key="user.id")

    user: Optional[User] = Relationship(back_populates="transactions")
    category: Optional[Category] = Relationship(back_populates="transactions")
    tags: list[Tag] = Relationship(
        back_populates="transactions", link_model=TransactionTagLink
    )


# ---------- Pydantic-схемы (создание / чтение) ----------
class CategoryCreate(SQLModel):
    title: str
    user_id: Optional[int] = None


class CategoryRead(SQLModel):
    id: int
    title: str
    user_id: Optional[int] = None


class TagCreate(SQLModel):
    name: str


class TagRead(SQLModel):
    id: int
    name: str


class TransactionCreate(SQLModel):
    title: str
    amount: float
    transaction_type: TransactionType
    category_id: Optional[int] = None
    user_id: Optional[int] = None


class TransactionRead(SQLModel):
    id: int
    title: str
    amount: float
    transaction_type: TransactionType
    category_id: Optional[int] = None
    user_id: Optional[int] = None


class TransactionReadDetailed(TransactionRead):
    category: Optional[CategoryRead] = None
    tags: list[TagRead] = []
