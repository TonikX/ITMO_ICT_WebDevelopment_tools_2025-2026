from typing import TypeVar

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.db import Base

ModelT = TypeVar("ModelT", bound=Base)


def get_owned_or_404(db: Session, model: type[ModelT], object_id: int, user_id: int) -> ModelT:
    item = db.get(model, object_id)
    if item is None or getattr(item, "user_id", None) != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"{model.__name__} not found")
    return item


def apply_changes(item: Base, changes: dict[str, object]) -> None:
    for field, value in changes.items():
        setattr(item, field, value)
