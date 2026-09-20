from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession
from app.api.utils import commit_or_409
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate, CategoryWithChildren

router = APIRouter(prefix="/categories", tags=["categories"])


def get_category_or_404(db: DbSession, category_id: int, owner_id: int) -> Category:
    category = db.scalar(select(Category).where(Category.id == category_id, Category.owner_id == owner_id))
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return category


def validate_parent(db: DbSession, owner_id: int, parent_id: int | None) -> None:
    if parent_id is not None:
        get_category_or_404(db, parent_id, owner_id)


def validate_parent_update(db: DbSession, owner_id: int, category_id: int, parent_id: int | None) -> None:
    if parent_id is None:
        return
    if parent_id == category_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category cannot be its own parent",
        )
    visited: set[int] = set()
    current = get_category_or_404(db, parent_id, owner_id)
    while current is not None:
        if current.id == category_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category parent cycle is not allowed",
            )
        if current.id in visited:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category tree already contains a cycle",
            )
        visited.add(current.id)
        current = current.parent


def validate_type_change(category: Category, next_type: str) -> None:
    if category.type == next_type:
        return
    if category.transactions or category.budgets:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category with transactions or budgets cannot change type",
        )


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate, db: DbSession, current_user: CurrentUser) -> Category:
    validate_parent(db, current_user.id, payload.parent_id)
    existing = db.scalar(
        select(Category).where(
            Category.owner_id == current_user.id,
            Category.name == payload.name,
            Category.type == payload.type,
        )
    )
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category already exists")
    category = Category(owner_id=current_user.id, **payload.model_dump())
    db.add(category)
    commit_or_409(db, "Category already exists")
    db.refresh(category)
    return category


@router.get("", response_model=list[CategoryRead])
def list_categories(db: DbSession, current_user: CurrentUser) -> list[Category]:
    return list(db.scalars(select(Category).where(Category.owner_id == current_user.id).order_by(Category.id)))


@router.get("/{category_id}", response_model=CategoryWithChildren)
def read_category(category_id: int, db: DbSession, current_user: CurrentUser) -> Category:
    category = db.scalar(
        select(Category)
        .options(selectinload(Category.children))
        .where(Category.id == category_id, Category.owner_id == current_user.id)
    )
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return category


@router.patch("/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> Category:
    category = get_category_or_404(db, category_id, current_user.id)
    data = payload.model_dump(exclude_unset=True)
    if "parent_id" in data:
        validate_parent_update(db, current_user.id, category_id, data["parent_id"])
    next_name = data.get("name", category.name)
    next_type = data.get("type", category.type)
    validate_type_change(category, next_type)
    existing = db.scalar(
        select(Category).where(
            Category.owner_id == current_user.id,
            Category.name == next_name,
            Category.type == next_type,
            Category.id != category_id,
        )
    )
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category already exists")
    for field, value in data.items():
        setattr(category, field, value)
    commit_or_409(db, "Category already exists")
    db.refresh(category)
    return category


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int, db: DbSession, current_user: CurrentUser) -> None:
    category = get_category_or_404(db, category_id, current_user.id)
    db.delete(category)
    db.commit()
