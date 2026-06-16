from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.db.session import get_session
from app.models.book import BookTagLink, Tag
from app.schemas.book import BookTagLinkCreate, TagCreate, TagRead

router = APIRouter(prefix="/tags", tags=["tags"])


@router.post("", response_model=TagRead, status_code=status.HTTP_201_CREATED)
def create_tag(payload: TagCreate, session: Annotated[Session, Depends(get_session)]) -> Tag:
    tag = Tag.model_validate(payload)
    session.add(tag)
    session.commit()
    session.refresh(tag)
    return tag


@router.get("", response_model=list[TagRead])
def list_tags(session: Annotated[Session, Depends(get_session)]) -> list[Tag]:
    return list(session.exec(select(Tag)).all())


@router.post("/links", status_code=status.HTTP_201_CREATED)
def create_book_tag_link(
    payload: BookTagLinkCreate,
    session: Annotated[Session, Depends(get_session)],
) -> BookTagLink:
    link = session.get(BookTagLink, (payload.book_id, payload.tag_id))
    if link:
        link.relevance = payload.relevance
    else:
        link = BookTagLink.model_validate(payload)
    session.add(link)
    session.commit()
    session.refresh(link)
    return link


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(tag_id: int, session: Annotated[Session, Depends(get_session)]) -> None:
    tag = session.get(Tag, tag_id)
    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found")
    session.delete(tag)
    session.commit()
