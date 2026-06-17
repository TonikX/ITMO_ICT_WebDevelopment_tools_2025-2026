from enum import Enum

from pydantic import BaseModel


class TransactionType(str, Enum):
    income = "income"
    expense = "expense"


class Category(BaseModel):
    id: int
    title: str


class Tag(BaseModel):
    id: int
    name: str


class Transaction(BaseModel):
    id: int
    title: str
    amount: float
    transaction_type: TransactionType
    category: Category
    tags: list[Tag] = []
