from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

from models.link import TransactionTagLink

if TYPE_CHECKING:
    from models.transaction import Transaction


class Tag(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str

    transactions: list["Transaction"] = Relationship(
        back_populates="tags", link_model=TransactionTagLink
    )
