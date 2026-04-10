from enum import Enum
from typing import List
from datetime import date
from pydantic import BaseModel


class User(BaseModel):
    id: int
    full_name: str
    email: str
    login: str
    password: str


class Type(Enum):
    income = "income"
    expenses = "expenses"


class AccountType(str, Enum):
    debit_card = "debit_card"
    credit_card = "credit_card"
    savings = "savings"
    investment = "investment"


class Category(BaseModel):
    id: int
    title: str
    description: str


class Transaction(BaseModel):
    id: int
    date: date
    name: str
    amount: float
    description: str | None = None
    category: Category


class Budget(BaseModel):
    id: int
    name: str
    start_limit: float
    cur_limit: float
    start: date
    end: date
    description: str
    transactions: List[Transaction]


class Account(BaseModel):
    id: int
    user_id: int
    name: str
    type: AccountType
    currency: str = "RUB"
    current_balance: float = 0.0
