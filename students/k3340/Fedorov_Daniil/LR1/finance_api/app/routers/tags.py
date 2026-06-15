from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.auth_utils import get_current_user
from app.connection import get_session
from app.models import (
    Tag,
    TagCreate,
    TagRead,
    TagUpdate,
    TransactionTagLink,
    User,
)

router = APIRouter(prefix="/tags", tags=["Tags"])


@router.post("/", response_model=TagRead)
def create_tag(
        tag_data: TagCreate,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user),
):
    tag = Tag.model_validate(tag_data)

    session.add(tag)
    session.commit()
    session.refresh(tag)
    return tag

@router.get("/", response_model=list[TagRead])
def get_tags(
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user),
):
    tags = session.exec(select(Tag)).all()
    return tags

@router.get("/{tag_id}", response_model=TagRead)
def get_tag(
        tag_id: int,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user),
):
    tag = session.get(Tag, tag_id)

    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found")

    return tag

@router.patch("/{tag_id}", response_model=TagRead)
def update_tag(
        tag_id: int,
        tag_data: TagUpdate,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user),
):
    tag = session.get(Tag, tag_id)
    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found")

    tag_dict = tag_data.model_dump(exclude_unset=True)

    for key, value in tag_dict.items():
        setattr(tag, key, value)

    session.add(tag)
    session.commit()
    session.refresh(tag)
    return tag


@router.delete("/{tag_id}")
def delete_tag(
        tag_id: int,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user),
):
    tag = session.get(Tag, tag_id)
    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found")

    links = session.exec(select(TransactionTagLink).where(TransactionTagLink.tag_id == tag_id)).all()

    for link in links:
        session.delete(link)

    session.delete(tag)
    session.commit()

    return {"message": "Tag deleted successfully"}
