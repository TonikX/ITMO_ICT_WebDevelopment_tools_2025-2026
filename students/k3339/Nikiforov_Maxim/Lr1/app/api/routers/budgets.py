from datetime import date
from decimal import Decimal

from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.api.dependencies import CurrentUser, DbSession
from app.models.budget import Budget
from app.models.category import Category
from app.models.transaction import Transaction
from app.schemas.budget import BudgetCreate, BudgetRead, BudgetStatus, BudgetUpdate
from app.services.common import apply_changes, get_owned_or_404

router = APIRouter(prefix="/budgets", tags=["budgets"])


@router.post("", response_model=BudgetRead, status_code=status.HTTP_201_CREATED)
def create_budget(payload: BudgetCreate, current_user: CurrentUser, db: DbSession) -> Budget:
    get_owned_or_404(db, Category, payload.category_id, current_user.id)
    item = Budget(user_id=current_user.id, **payload.model_dump())
    db.add(item)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Budget for this category and period already exists") from None
    db.refresh(item)
    return item


@router.get("", response_model=list[BudgetRead])
def list_budgets(current_user: CurrentUser, db: DbSession) -> list[Budget]:
    return list(db.scalars(select(Budget).where(Budget.user_id == current_user.id).order_by(Budget.period_start.desc())))


@router.get("/status", response_model=list[BudgetStatus])
def budget_statuses(current_user: CurrentUser, db: DbSession, on_date: date | None = None) -> list[BudgetStatus]:
    check_date = on_date or date.today()
    budgets = list(
        db.scalars(
            select(Budget).where(
                Budget.user_id == current_user.id,
                Budget.period_start <= check_date,
                Budget.period_end >= check_date,
            )
        )
    )
    result: list[BudgetStatus] = []
    for budget in budgets:
        spent = db.scalar(
            select(func.coalesce(func.sum(Transaction.amount), 0)).where(
                Transaction.user_id == current_user.id,
                Transaction.category_id == budget.category_id,
                Transaction.kind == "expense",
                Transaction.occurred_on.between(budget.period_start, budget.period_end),
            )
        )
        spent_decimal = Decimal(spent or 0)
        category = db.get(Category, budget.category_id)
        result.append(
            BudgetStatus(
                id=budget.id,
                user_id=budget.user_id,
                category_id=budget.category_id,
                limit_amount=budget.limit_amount,
                period_start=budget.period_start,
                period_end=budget.period_end,
                category_name=category.name if category else "deleted",
                spent=spent_decimal,
                remaining=budget.limit_amount - spent_decimal,
                exceeded=spent_decimal > budget.limit_amount,
            )
        )
    return result


@router.get("/{budget_id}", response_model=BudgetRead)
def get_budget(budget_id: int, current_user: CurrentUser, db: DbSession) -> Budget:
    return get_owned_or_404(db, Budget, budget_id, current_user.id)


@router.patch("/{budget_id}", response_model=BudgetRead)
def update_budget(payload: BudgetUpdate, budget_id: int, current_user: CurrentUser, db: DbSession) -> Budget:
    item = get_owned_or_404(db, Budget, budget_id, current_user.id)
    changes = payload.model_dump(exclude_unset=True)
    new_start = changes.get("period_start", item.period_start)
    new_end = changes.get("period_end", item.period_end)
    if new_end < new_start:  # type: ignore[operator]
        raise HTTPException(status_code=422, detail="period_end must be on or after period_start")
    apply_changes(item, changes)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Budget conflicts with an existing period") from None
    db.refresh(item)
    return item


@router.delete("/{budget_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_budget(budget_id: int, current_user: CurrentUser, db: DbSession) -> Response:
    db.delete(get_owned_or_404(db, Budget, budget_id, current_user.id))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
