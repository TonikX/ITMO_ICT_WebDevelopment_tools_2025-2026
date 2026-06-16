from datetime import date

from sqlmodel import SQLModel

from app.enums import TripStatus
from app.schemas.message import MessageReadWithAuthor
from app.schemas.participant import ParticipantReadWithUser
from app.schemas.route import RoutePointRead
from app.schemas.tag import TagRead
from app.schemas.user import UserRead


class TripBase(SQLModel):
    title: str
    origin: str
    destination: str
    start_date: date
    end_date: date
    duration_days: int | None = None
    description: str | None = None
    status: TripStatus = TripStatus.planned


class TripCreate(TripBase):
    pass


class TripUpdate(SQLModel):
    title: str | None = None
    origin: str | None = None
    destination: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    duration_days: int | None = None
    description: str | None = None
    status: TripStatus | None = None


class TripRead(TripBase):
    id: int
    organizer_id: int


class TripReadDetailed(TripRead):
    organizer: UserRead
    route_points: list[RoutePointRead] = []
    participants: list[ParticipantReadWithUser] = []
    messages: list[MessageReadWithAuthor] = []
    tags: list[TagRead] = []
