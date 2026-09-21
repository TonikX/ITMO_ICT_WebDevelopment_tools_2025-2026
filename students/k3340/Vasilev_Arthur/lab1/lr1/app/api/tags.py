from fastapi import APIRouter, HTTPException
from sqlmodel import select

from app.core.deps import CurrentUserDep, SessionDep
from app.models.tag import Tag, TaskTagLink
from app.schemas.tag import TagCreate, TagRead, TagUpdate

router = APIRouter(prefix="/tags", tags=["tags"])


@router.get("/", response_model=list[TagRead])
def list_tags(session: SessionDep, current_user: CurrentUserDep) -> list[Tag]:
    return list(session.exec(select(Tag)).all())


@router.get("/{tag_id}", response_model=TagRead)
def get_tag(tag_id: int, session: SessionDep, current_user: CurrentUserDep) -> Tag:
    tag = session.get(Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Тег не найден")
    return tag


@router.post("/", response_model=TagRead, status_code=201)
def create_tag(payload: TagCreate, session: SessionDep, current_user: CurrentUserDep) -> Tag:
    if session.exec(select(Tag).where(Tag.name == payload.name)).first():
        raise HTTPException(status_code=409, detail="Тег с таким названием уже существует")
    tag = Tag(**payload.model_dump())
    session.add(tag)
    session.commit()
    session.refresh(tag)
    return tag


@router.patch("/{tag_id}", response_model=TagRead)
def update_tag(
    tag_id: int, payload: TagUpdate, session: SessionDep, current_user: CurrentUserDep
) -> Tag:
    tag = session.get(Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Тег не найден")
    duplicate = session.exec(
        select(Tag).where(Tag.name == payload.name, Tag.id != tag_id)
    ).first()
    if duplicate:
        raise HTTPException(status_code=409, detail="Тег с таким названием уже существует")
    tag.name = payload.name
    session.add(tag)
    session.commit()
    session.refresh(tag)
    return tag


@router.delete("/{tag_id}", status_code=204)
def delete_tag(tag_id: int, session: SessionDep, current_user: CurrentUserDep) -> None:
    tag = session.get(Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Тег не найден")
    for link in session.exec(select(TaskTagLink).where(TaskTagLink.tag_id == tag_id)).all():
        session.delete(link)
    session.delete(tag)
    session.commit()
