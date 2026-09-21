from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession
from app.api.utils import commit_or_409
from app.api.routers.categories import get_category_or_404
from app.models.budget import Budget
from app.models.enums import CategoryType
from app.schemas.budget import BudgetCreate, BudgetDetail, BudgetUpdate

router = APIRouter(prefix="/budgets", tags=["budgets"])


def validate_budget_category(db: DbSession, category_id: int, owner_id: int) -> None:
    category = get_category_or_404(db, category_id, owner_id)
    if category.type != CategoryType.expense:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Budget can be created only for expense categories",
        )


def get_budget_or_404(db: DbSession, budget_id: int, owner_id: int) -> Budget:
    budget = db.scalar(
        select(Budget)
        .options(selectinload(Budget.category))
        .where(Budget.id == budget_id, Budget.owner_id == owner_id)
    )
    if budget is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Budget not found")
    return budget


@router.post("", response_model=BudgetDetail, status_code=status.HTTP_201_CREATED)
def create_budget(payload: BudgetCreate, db: DbSession, current_user: CurrentUser) -> Budget:
    validate_budget_category(db, payload.category_id, current_user.id)
    existing = db.scalar(
        select(Budget).where(
            Budget.owner_id == current_user.id,
            Budget.category_id == payload.category_id,
            Budget.period_start == payload.period_start,
        )
    )
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Budget already exists")
    budget = Budget(owner_id=current_user.id, **payload.model_dump())
    db.add(budget)
    commit_or_409(db, "Budget already exists")
    return get_budget_or_404(db, budget.id, current_user.id)


@router.get("", response_model=list[BudgetDetail])
def list_budgets(db: DbSession, current_user: CurrentUser) -> list[Budget]:
    return list(
        db.scalars(
            select(Budget)
            .options(selectinload(Budget.category))
            .where(Budget.owner_id == current_user.id)
            .order_by(Budget.period_start.desc(), Budget.id.desc())
        )
    )


@router.get("/{budget_id}", response_model=BudgetDetail)
def read_budget(budget_id: int, db: DbSession, current_user: CurrentUser) -> Budget:
    return get_budget_or_404(db, budget_id, current_user.id)


@router.patch("/{budget_id}", response_model=BudgetDetail)
def update_budget(budget_id: int, payload: BudgetUpdate, db: DbSession, current_user: CurrentUser) -> Budget:
    budget = get_budget_or_404(db, budget_id, current_user.id)
    data = payload.model_dump(exclude_unset=True)
    if "category_id" in data:
        validate_budget_category(db, data["category_id"], current_user.id)
    next_category_id = data.get("category_id", budget.category_id)
    next_period_start = data.get("period_start", budget.period_start)
    existing = db.scalar(
        select(Budget).where(
            Budget.owner_id == current_user.id,
            Budget.category_id == next_category_id,
            Budget.period_start == next_period_start,
            Budget.id != budget_id,
        )
    )
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Budget already exists")
    for field, value in data.items():
        setattr(budget, field, value)
    commit_or_409(db, "Budget already exists")
    return get_budget_or_404(db, budget_id, current_user.id)


@router.delete("/{budget_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_budget(budget_id: int, db: DbSession, current_user: CurrentUser) -> None:
    budget = get_budget_or_404(db, budget_id, current_user.id)
    db.delete(budget)
    db.commit()
