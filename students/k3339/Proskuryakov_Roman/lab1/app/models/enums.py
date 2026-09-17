from enum import StrEnum


class TransactionType(StrEnum):
    """Направление денежного потока."""

    income = "income"
    expense = "expense"


class PeriodType(StrEnum):
    """Период, на который задан лимит бюджета."""

    daily = "daily"
    weekly = "weekly"
    monthly = "monthly"
    yearly = "yearly"
