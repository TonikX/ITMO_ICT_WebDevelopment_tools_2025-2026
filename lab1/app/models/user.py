from datetime import datetime
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.message import Message
    from app.models.participant import TripParticipant
    from app.models.trip import Trip


class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    hashed_password: str
    full_name: str
    bio: str | None = None
    skills: str | None = None
    experience: str | None = None
    preferences: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    trips: list["Trip"] = Relationship(back_populates="organizer")
    participations: list["TripParticipant"] = Relationship(back_populates="user")
    messages: list["Message"] = Relationship(back_populates="author")
