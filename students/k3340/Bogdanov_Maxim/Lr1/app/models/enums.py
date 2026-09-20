from enum import StrEnum


class AccountType(StrEnum):
    cash = "cash"
    debit_card = "debit_card"
    credit_card = "credit_card"
    savings = "savings"


class CategoryType(StrEnum):
    income = "income"
    expense = "expense"


class TransactionType(StrEnum):
    income = "income"
    expense = "expense"


class GoalStatus(StrEnum):
    active = "active"
    completed = "completed"
    archived = "archived"

