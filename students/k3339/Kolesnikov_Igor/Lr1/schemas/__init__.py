from typing import Optional

from sqlmodel import SQLModel

from models.transaction import TransactionType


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


class CategoryReadDetailed(CategoryRead):
    """Категория со списком своих операций (one-to-many)."""

    transactions: list[TransactionRead] = []


class TransactionTagAttach(SQLModel):
    """Тело запроса для привязки тега к операции (many-to-many + доп. поле)."""

    tag_id: int
    importance_level: int = 1


class TagLinkRead(SQLModel):
    """Тег в составе операции вместе с полем ассоциативной сущности."""

    tag_id: int
    name: str
    importance_level: int
