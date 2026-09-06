from datetime import date
from decimal import Decimal

from fastapi import APIRouter, HTTPException
from sqlalchemy import func, select

from app.api.dependencies import CurrentUser, DbSession
from app.models.category import Category
from app.models.transaction import Transaction
from app.schemas.report import CategoryTotal, FinanceReport

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/summary", response_model=FinanceReport)
def summary(
    current_user: CurrentUser,
    db: DbSession,
    date_from: date,
    date_to: date,
) -> FinanceReport:
    if date_to < date_from:
        raise HTTPException(status_code=422, detail="date_to must be on or after date_from")
    base_filters = (
        Transaction.user_id == current_user.id,
        Transaction.occurred_on.between(date_from, date_to),
    )
    income = Decimal(
        db.scalar(select(func.coalesce(func.sum(Transaction.amount), 0)).where(*base_filters, Transaction.kind == "income")) or 0
    )
    expenses = Decimal(
        db.scalar(select(func.coalesce(func.sum(Transaction.amount), 0)).where(*base_filters, Transaction.kind == "expense")) or 0
    )
    rows = db.execute(
        select(Category.id, Category.name, func.sum(Transaction.amount))
        .join(Transaction, Transaction.category_id == Category.id)
        .where(*base_filters, Transaction.kind == "expense")
        .group_by(Category.id, Category.name)
        .order_by(func.sum(Transaction.amount).desc())
    ).all()
    return FinanceReport(
        date_from=date_from,
        date_to=date_to,
        income=income,
        expenses=expenses,
        balance_change=income - expenses,
        expenses_by_category=[CategoryTotal(category_id=row[0], category_name=row[1], total=row[2]) for row in rows],
    )
