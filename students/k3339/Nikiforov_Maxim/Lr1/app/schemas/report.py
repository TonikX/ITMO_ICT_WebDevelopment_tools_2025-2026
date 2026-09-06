from datetime import date
from decimal import Decimal

from app.schemas.common import ORMModel


class CategoryTotal(ORMModel):
    category_id: int
    category_name: str
    total: Decimal


class FinanceReport(ORMModel):
    date_from: date
    date_to: date
    income: Decimal
    expenses: Decimal
    balance_change: Decimal
    expenses_by_category: list[CategoryTotal]
