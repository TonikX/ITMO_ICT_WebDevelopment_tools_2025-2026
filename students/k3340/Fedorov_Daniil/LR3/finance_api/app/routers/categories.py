from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.auth_utils import get_current_user
from app.connection import get_session
from app.models import (
    Budget,
    Category,
    CategoryCreate,
    CategoryRead,
    CategoryUpdate,
    Transaction,
    User,
)

router = APIRouter(prefix="/categories",tags=["Categories"])

@router.post("/",response_model=CategoryRead)
def create_category(
        category_data: CategoryCreate,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user)
):
    category = Category.model_validate(category_data)

    session.add(category)
    session.commit()
    session.refresh(category)

    return category

@router.get("/",response_model=list[CategoryRead])
def get_categories(
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user)
):
    categories = session.exec(select(Category)).all()
    return categories

@router.get("/{category_id}", response_model=CategoryRead)
def get_category(
        category_id: int,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user)
):
    category = session.get(Category, category_id)

    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    return category


@router.patch("/{category_id}", response_model=CategoryRead)
def update_category(
        category_id: int,
        category_data: CategoryUpdate,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user)
):
    category = session.get(Category, category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    category_dict = category_data.model_dump(exclude_unset=True)

    for key, value in category_dict.items():
        setattr(category, key, value)

    session.add(category)
    session.commit()
    session.refresh(category)
    return category


@router.delete("/{category_id}")
def delete_category(
        category_id: int,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user)
):
    category = session.get(Category, category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    transaction = session.exec(select(Transaction).where(Transaction.category_id == category_id)).first()

    budget = session.exec(select(Budget).where(Budget.category_id == category_id)).first()

    if transaction or budget:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category is used in transactions or budgets")


    session.delete(category)
    session.commit()
    return {"message": "Category deleted successfully"}
