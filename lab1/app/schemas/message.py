from datetime import datetime

from sqlmodel import SQLModel

from app.schemas.user import UserRead


class MessageBase(SQLModel):
    content: str


class MessageCreate(MessageBase):
    pass


class MessageRead(MessageBase):
    id: int
    trip_id: int
    author_id: int
    created_at: datetime


class MessageReadWithAuthor(MessageRead):
    author: UserRead
