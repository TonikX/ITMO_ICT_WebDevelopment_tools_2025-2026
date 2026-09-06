from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.api.dependencies import CurrentUser, DbSession
from app.models.tag import Tag
from app.schemas.tag import TagCreate, TagRead, TagUpdate
from app.services.common import get_owned_or_404

router = APIRouter(prefix="/tags", tags=["tags"])


@router.post("", response_model=TagRead, status_code=status.HTTP_201_CREATED)
def create_tag(payload: TagCreate, current_user: CurrentUser, db: DbSession) -> Tag:
    item = Tag(user_id=current_user.id, name=payload.name)
    db.add(item)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Tag already exists") from None
    db.refresh(item)
    return item


@router.get("", response_model=list[TagRead])
def list_tags(current_user: CurrentUser, db: DbSession) -> list[Tag]:
    return list(db.scalars(select(Tag).where(Tag.user_id == current_user.id).order_by(Tag.name)))


@router.get("/{tag_id}", response_model=TagRead)
def get_tag(tag_id: int, current_user: CurrentUser, db: DbSession) -> Tag:
    return get_owned_or_404(db, Tag, tag_id, current_user.id)


@router.patch("/{tag_id}", response_model=TagRead)
def update_tag(payload: TagUpdate, tag_id: int, current_user: CurrentUser, db: DbSession) -> Tag:
    item = get_owned_or_404(db, Tag, tag_id, current_user.id)
    item.name = payload.name
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Tag already exists") from None
    db.refresh(item)
    return item


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(tag_id: int, current_user: CurrentUser, db: DbSession) -> Response:
    db.delete(get_owned_or_404(db, Tag, tag_id, current_user.id))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
