from enum import Enum
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


class ExchangeStatus(str, Enum):
    pending = "pending"
    accepted = "accepted"
    rejected = "rejected"
    completed = "completed"


class ExchangeRequest(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    message: str = ""
    status: ExchangeStatus = ExchangeStatus.pending
    requester_id: int = Field(foreign_key="user.id")
    book_id: int = Field(foreign_key="book.id")
    requester: Optional["User"] = Relationship()
    book: Optional["Book"] = Relationship()
