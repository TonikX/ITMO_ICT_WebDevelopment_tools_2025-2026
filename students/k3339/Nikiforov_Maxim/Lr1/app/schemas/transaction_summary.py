from datetime import date
from decimal import Decimal

from app.schemas.common import ORMModel


class TransactionSummary(ORMModel):
    id: int
    amount: Decimal
    kind: str
    occurred_on: date
    description: str | None
