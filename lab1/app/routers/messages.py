from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.auth.dependencies import get_current_user
from app.database import get_session
from app.models import Message, Trip, User
from app.schemas.message import MessageCreate, MessageRead, MessageReadWithAuthor

router = APIRouter(prefix="/trips/{trip_id}/messages", tags=["messages"])


@router.post("", response_model=MessageRead, status_code=status.HTTP_201_CREATED)
def post_message(
    trip_id: int,
    data: MessageCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> Message:
    if not session.get(Trip, trip_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trip not found")
    message = Message(
        trip_id=trip_id, author_id=current_user.id, content=data.content
    )
    session.add(message)
    session.commit()
    session.refresh(message)
    return message


@router.get("", response_model=list[MessageReadWithAuthor])
def list_messages(
    trip_id: int, session: Session = Depends(get_session)
) -> list[Message]:
    return session.exec(
        select(Message)
        .where(Message.trip_id == trip_id)
        .order_by(Message.created_at)
    ).all()
