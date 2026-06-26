from enum import Enum
from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

from models.link import TransactionTagLink

if TYPE_CHECKING:
    from models.category import Category
    from models.tag import Tag
    from models.user import User


class TransactionType(str, Enum):
    income = "income"
    expense = "expense"


class Transaction(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    amount: float
    transaction_type: TransactionType
    category_id: Optional[int] = Field(default=None, foreign_key="category.id")
    user_id: Optional[int] = Field(default=None, foreign_key="user.id")

    user: Optional["User"] = Relationship(back_populates="transactions")
    category: Optional["Category"] = Relationship(back_populates="transactions")
    tags: list["Tag"] = Relationship(
        back_populates="transactions", link_model=TransactionTagLink
    )
