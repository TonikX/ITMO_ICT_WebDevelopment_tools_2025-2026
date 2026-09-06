from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import Field

from app.schemas.account import AccountRead
from app.schemas.category import CategoryRead
from app.schemas.common import ORMModel
from app.schemas.tag import TagLinkInput, TagLinkRead
from app.schemas.transaction_summary import TransactionSummary


class TransactionCreate(ORMModel):
    account_id: int
    category_id: int
    amount: Decimal = Field(gt=0)
    kind: Literal["income", "expense"]
    occurred_on: date
    description: str | None = Field(default=None, max_length=1000)
    tags: list[TagLinkInput] = Field(default_factory=list)


class TransactionUpdate(ORMModel):
    account_id: int | None = None
    category_id: int | None = None
    amount: Decimal | None = Field(default=None, gt=0)
    kind: Literal["income", "expense"] | None = None
    occurred_on: date | None = None
    description: str | None = Field(default=None, max_length=1000)
    tags: list[TagLinkInput] | None = None


class TransactionRead(TransactionSummary):
    user_id: int
    account_id: int
    category_id: int
    created_at: datetime
    account: AccountRead
    category: CategoryRead
    tag_links: list[TagLinkRead]
