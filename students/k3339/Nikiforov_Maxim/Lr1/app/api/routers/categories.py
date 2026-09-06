from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.api.dependencies import CurrentUser, DbSession
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from app.services.common import apply_changes, get_owned_or_404

router = APIRouter(prefix="/categories", tags=["categories"])


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate, current_user: CurrentUser, db: DbSession) -> Category:
    item = Category(user_id=current_user.id, **payload.model_dump())
    db.add(item)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Category already exists") from None
    db.refresh(item)
    return item


@router.get("", response_model=list[CategoryRead])
def list_categories(current_user: CurrentUser, db: DbSession) -> list[Category]:
    return list(db.scalars(select(Category).where(Category.user_id == current_user.id).order_by(Category.name)))


@router.get("/{category_id}", response_model=CategoryRead)
def get_category(category_id: int, current_user: CurrentUser, db: DbSession) -> Category:
    return get_owned_or_404(db, Category, category_id, current_user.id)


@router.patch("/{category_id}", response_model=CategoryRead)
def update_category(payload: CategoryUpdate, category_id: int, current_user: CurrentUser, db: DbSession) -> Category:
    item = get_owned_or_404(db, Category, category_id, current_user.id)
    apply_changes(item, payload.model_dump(exclude_unset=True))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Category conflicts with an existing category") from None
    db.refresh(item)
    return item


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int, current_user: CurrentUser, db: DbSession) -> Response:
    db.delete(get_owned_or_404(db, Category, category_id, current_user.id))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Category is used by transactions") from None
    return Response(status_code=status.HTTP_204_NO_CONTENT)
