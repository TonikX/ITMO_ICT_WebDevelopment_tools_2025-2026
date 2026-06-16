from datetime import datetime

from sqlmodel import SQLModel

from app.enums import ParticipantRole, ParticipantStatus
from app.schemas.user import UserRead


class ParticipantCreate(SQLModel):
    user_id: int
    role: ParticipantRole = ParticipantRole.companion
    status: ParticipantStatus = ParticipantStatus.pending
    note: str | None = None


class ParticipantUpdate(SQLModel):
    role: ParticipantRole | None = None
    status: ParticipantStatus | None = None
    note: str | None = None


class ParticipantRead(SQLModel):
    id: int
    trip_id: int
    user_id: int
    role: ParticipantRole
    status: ParticipantStatus
    note: str | None = None
    joined_at: datetime


class ParticipantReadWithUser(ParticipantRead):
    user: UserRead
