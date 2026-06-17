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
