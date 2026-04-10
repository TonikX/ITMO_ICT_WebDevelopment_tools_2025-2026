from enum import Enum
from typing import List
from datetime import date
from sqlmodel import SQLModel, Field, Relationship


class Type(Enum):
    income = "income"
    expenses = "expenses"


class AccountType(str, Enum):
    debit_card = "debit_card"
    credit_card = "credit_card"
    savings = "savings"
    investment = "investment"


class UserDefault(SQLModel):
    full_name: str
    age: int | None
    email: str
    login: str
    password: str


class User(UserDefault, table=True):
    id: int | None = Field(default=None, primary_key=True)
    budgets: List["Budget"] = Relationship(back_populates="user")
    accounts: List["Account"] = Relationship(back_populates="user")


class CategoryDefault(SQLModel):
    title: str
    description: str | None = None


class Category(CategoryDefault, table=True):
    id: int | None = Field(default=None, primary_key=True)
    transactions: List["Transaction"] = Relationship(back_populates="category")


class BudgetDefault(SQLModel):
    name: str
    planned_amount: float
    spent_amount: float
    start_date: date
    end_date: date
    description: str | None = None


class Budget(BudgetDefault, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int | None = Field(foreign_key="user.id")
    user: User = Relationship(back_populates="budgets")
    transactions: List["Transaction"] = Relationship(back_populates="budget")


class TransactionDefault(SQLModel):
    date: date
    name: str
    amount: float
    type: Type
    description: str | None = None
    category_id: int | None = Field(foreign_key="category.id")
    budget_id: int | None = Field(foreign_key="budget.id")


class Transaction(TransactionDefault, table=True):
    id: int | None = Field(default=None, primary_key=True)
    category: Category | None = Relationship(back_populates="transactions")
    budget: Budget | None = Relationship(back_populates="transactions")


class AccountDefault(SQLModel):
    name: str
    type: AccountType
    currency: str = "RUB"
    current_balance: float


class Account(AccountDefault, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int | None = Field(foreign_key="user.id")
    user: User | None = Relationship(back_populates="accounts")
