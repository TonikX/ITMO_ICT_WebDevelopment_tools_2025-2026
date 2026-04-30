from enum import Enum
from typing import List
from datetime import date
from sqlmodel import SQLModel, Field, Relationship


class Type(Enum):
    income = "income"
    expenses = "expenses"


class AccountType(Enum):
    debit_card = "debit_card"
    credit_card = "credit_card"
    savings = "savings"
    investment = "investment"


class UserDefault(SQLModel):
    full_name: str
    age: int | None = None
    email: str
    login: str = Field(unique=True, index=True)


class UserCreate(UserDefault):
    password: str


class UserLogin(SQLModel):
    login: str
    password: str


class ResetPassword(SQLModel):
    old: str
    new: str


class User(UserDefault, table=True):
    id: int | None = Field(default=None, primary_key=True)
    hash_password: str = Field(min_length=4)
    budgets: List["Budget"] = Relationship(back_populates="user",
                                           sa_relationship_kwargs={"cascade": "all, delete-orphan"})
    accounts: List["Account"] = Relationship(back_populates="user",
                                             sa_relationship_kwargs={"cascade": "all, delete-orphan"})


class CategoryDefault(SQLModel):
    title: str
    description: str | None = None


class Category(CategoryDefault, table=True):
    id: int | None = Field(default=None, primary_key=True)
    transactions: List["Transaction"] = Relationship(back_populates="category")


class CategoryOut(CategoryDefault):
    id: int


class BudgetDefault(SQLModel):
    name: str
    planned_amount: float
    spent_amount: float
    start_date: date
    end_date: date
    description: str | None = None


class Budget(BudgetDefault, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_login: str | None = Field(foreign_key="user.login")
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


class TransactionRead(SQLModel):
    id: int
    date: date
    name: str
    amount: float
    type: Type
    description: str | None = None
    category: CategoryOut


class BudgetTransactionRead(SQLModel):
    id: int
    date: date
    name: str
    amount: float
    type: Type
    description: str | None = None
    category: CategoryOut


class CategoryTransactionRead(SQLModel):
    id: int
    date: date
    name: str
    amount: float
    type: Type
    description: str | None = None
    budget_id: int | None = Field(foreign_key="budget.id")


class BudgetRead(BudgetDefault):
    id: int
    transactions: List[BudgetTransactionRead] = []


class CategoryRead(CategoryDefault):
    id: int
    transactions: List[CategoryTransactionRead] = []


class AccountDefault(SQLModel):
    name: str
    type: AccountType
    currency: str = "RUB"
    current_balance: float


class Account(AccountDefault, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_login: str | None = Field(foreign_key="user.login")
    user: User | None = Relationship(back_populates="accounts")


class AccountRead(AccountDefault):
    id: int


class UserRead(UserDefault):
    id: int
    budgets: List[BudgetRead] = []
    accounts: List[AccountRead] = []
