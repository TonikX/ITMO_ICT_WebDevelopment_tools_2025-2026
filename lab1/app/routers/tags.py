from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.auth.dependencies import get_current_user
from app.database import get_session
from app.models import Tag, Trip, User
from app.schemas.tag import TagCreate, TagRead

router = APIRouter(tags=["tags"])


@router.post("/tags", response_model=TagRead, status_code=status.HTTP_201_CREATED)
def create_tag(
    data: TagCreate,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> Tag:
    if session.exec(select(Tag).where(Tag.name == data.name)).first():
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Tag already exists")
    tag = Tag(name=data.name)
    session.add(tag)
    session.commit()
    session.refresh(tag)
    return tag


@router.get("/tags", response_model=list[TagRead])
def list_tags(session: Session = Depends(get_session)) -> list[Tag]:
    return session.exec(select(Tag)).all()


@router.post("/trips/{trip_id}/tags/{tag_id}", response_model=list[TagRead])
def attach_tag(
    trip_id: int,
    tag_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> list[Tag]:
    trip = session.get(Trip, trip_id)
    tag = session.get(Tag, tag_id)
    if not trip or not tag:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trip or tag not found")
    if tag not in trip.tags:
        trip.tags.append(tag)
        session.add(trip)
        session.commit()
        session.refresh(trip)
    return trip.tags


@router.delete("/trips/{trip_id}/tags/{tag_id}", response_model=list[TagRead])
def detach_tag(
    trip_id: int,
    tag_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> list[Tag]:
    trip = session.get(Trip, trip_id)
    tag = session.get(Tag, tag_id)
    if not trip or not tag:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trip or tag not found")
    if tag in trip.tags:
        trip.tags.remove(tag)
        session.add(trip)
        session.commit()
        session.refresh(trip)
    return trip.tags
