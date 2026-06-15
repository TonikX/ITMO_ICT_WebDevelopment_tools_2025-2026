from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.auth_utils import get_current_user
from app.connection import get_session
from app.models import (
    Budget,
    BudgetCreate,
    BudgetRead,
    BudgetUpdate,
    Category,
    User,
)

router = APIRouter(prefix="/budgets", tags=["Budgets"])

@router.post("/", response_model=BudgetRead)
def create_budget(
    budget_data: BudgetCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    category = session.get(Category, budget_data.category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    if category.type != "expense":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Budget can be created only for expense category")
    budget = Budget.model_validate(budget_data, update={'user_id': current_user.id})

    session.add(budget)
    session.commit()
    session.refresh(budget)

    return budget


@router.get("/", response_model=list[BudgetRead])
def get_budgets(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    budgets = session.exec(select(Budget).where(Budget.user_id == current_user.id)).all()

    return budgets

@router.get("/{budget_id}", response_model=BudgetRead)
def get_budget(
        budget_id: int,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user),
):
    budget = session.get(Budget, budget_id)
    if budget is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Budget not found")
    if budget.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="You do not have access to this budget")

    return budget

@router.patch("/{budget_id}", response_model=BudgetRead)
def update_budget(
    budget_id: int,
    budget_data: BudgetUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    budget = session.get(Budget, budget_id)
    if budget is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Budget not found")

    if budget.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You do not have access to this budget")

    budget_dict = budget_data.model_dump(exclude_unset=True)

    new_category_id = budget_dict.get("category_id", budget.category_id)
    category = session.get(Category, new_category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    if category.type != "expense":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Budget can be created only for expense category")

    for key, value in budget_dict.items():
        setattr(budget, key, value)
    session.add(budget)
    session.commit()
    session.refresh(budget)
    return budget


@router.delete("/{budget_id}", response_model=BudgetRead)
def delete_budget(
    budget_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    budget = session.get(Budget, budget_id)
    if budget is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Budget not found")
    if budget.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You do not have access to this budget")
    session.delete(budget)
    session.commit()

    return {"message": "Budget deleted successfully"}


