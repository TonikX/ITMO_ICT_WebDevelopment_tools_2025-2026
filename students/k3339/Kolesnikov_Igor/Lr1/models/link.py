from typing import Optional

from sqlmodel import Field, SQLModel


class TransactionTagLink(SQLModel, table=True):
    """Ассоциативная сущность с дополнительным полем importance_level."""

    transaction_id: Optional[int] = Field(
        default=None, foreign_key="transaction.id", primary_key=True
    )
    tag_id: Optional[int] = Field(
        default=None, foreign_key="tag.id", primary_key=True
    )
    importance_level: int = Field(default=1)
