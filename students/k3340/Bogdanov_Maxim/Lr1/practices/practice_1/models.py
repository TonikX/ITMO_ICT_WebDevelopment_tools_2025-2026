from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class TransactionType(StrEnum):
    income = "income"
    expense = "expense"


class Account(BaseModel):
    id: int
    name: str
    currency: str = "RUB"


class Label(BaseModel):
    id: int
    name: str


class Transaction(BaseModel):
    id: int
    account: Account
    type: TransactionType
    amount_kopecks: int = Field(gt=0)
    occurred_at: datetime
    description: str | None = None
    labels: list[Label] = []
