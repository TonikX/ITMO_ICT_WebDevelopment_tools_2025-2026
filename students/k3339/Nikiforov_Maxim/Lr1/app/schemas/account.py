from datetime import datetime
from decimal import Decimal

from pydantic import Field

from app.schemas.common import ORMModel
from app.schemas.transaction_summary import TransactionSummary


class AccountCreate(ORMModel):
    name: str = Field(min_length=1, max_length=100)
    currency: str = Field(default="RUB", min_length=3, max_length=3)
    initial_balance: Decimal = Field(default=Decimal("0"), ge=0)


class AccountUpdate(ORMModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    initial_balance: Decimal | None = Field(default=None, ge=0)


class AccountRead(ORMModel):
    id: int
    user_id: int
    name: str
    currency: str
    initial_balance: Decimal
    created_at: datetime


class AccountDetail(AccountRead):
    transactions: list[TransactionSummary]
