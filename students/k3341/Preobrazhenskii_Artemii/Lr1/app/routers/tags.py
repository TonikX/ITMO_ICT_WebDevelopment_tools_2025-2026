from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.deps import get_current_user
from app.models.models import Tag, User
from app.schemas import TagCreate, TagPublic

router = APIRouter()


@router.post("", response_model=TagPublic, status_code=status.HTTP_201_CREATED)
def create_tag(body: TagCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)) -> TagPublic:
    tag = Tag(name=body.name.strip())
    db.add(tag)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tag exists") from None
    db.refresh(tag)
    return TagPublic.model_validate(tag)


@router.get("", response_model=list[TagPublic])
def list_tags(db: Session = Depends(get_db), _: User = Depends(get_current_user)) -> list[TagPublic]:
    rows = db.scalars(select(Tag).order_by(Tag.name)).all()
    return [TagPublic.model_validate(t) for t in rows]
