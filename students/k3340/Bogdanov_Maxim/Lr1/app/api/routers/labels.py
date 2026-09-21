from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.api.utils import commit_or_409
from app.models.label import Label
from app.schemas.label import LabelCreate, LabelRead, LabelUpdate

router = APIRouter(prefix="/labels", tags=["labels"])


def get_label_or_404(db: DbSession, label_id: int, owner_id: int) -> Label:
    label = db.scalar(select(Label).where(Label.id == label_id, Label.owner_id == owner_id))
    if label is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Label not found")
    return label


@router.post("", response_model=LabelRead, status_code=status.HTTP_201_CREATED)
def create_label(payload: LabelCreate, db: DbSession, current_user: CurrentUser) -> Label:
    existing = db.scalar(select(Label).where(Label.owner_id == current_user.id, Label.name == payload.name))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Label already exists")
    label = Label(owner_id=current_user.id, **payload.model_dump())
    db.add(label)
    commit_or_409(db, "Label already exists")
    db.refresh(label)
    return label


@router.get("", response_model=list[LabelRead])
def list_labels(db: DbSession, current_user: CurrentUser) -> list[Label]:
    return list(db.scalars(select(Label).where(Label.owner_id == current_user.id).order_by(Label.id)))


@router.get("/{label_id}", response_model=LabelRead)
def read_label(label_id: int, db: DbSession, current_user: CurrentUser) -> Label:
    return get_label_or_404(db, label_id, current_user.id)


@router.patch("/{label_id}", response_model=LabelRead)
def update_label(label_id: int, payload: LabelUpdate, db: DbSession, current_user: CurrentUser) -> Label:
    label = get_label_or_404(db, label_id, current_user.id)
    if payload.name is not None:
        existing = db.scalar(
            select(Label).where(
                Label.owner_id == current_user.id,
                Label.name == payload.name,
                Label.id != label_id,
            )
        )
        if existing is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Label already exists")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(label, field, value)
    commit_or_409(db, "Label already exists")
    db.refresh(label)
    return label


@router.delete("/{label_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_label(label_id: int, db: DbSession, current_user: CurrentUser) -> None:
    label = get_label_or_404(db, label_id, current_user.id)
    db.delete(label)
    db.commit()
