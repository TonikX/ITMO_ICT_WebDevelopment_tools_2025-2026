from datetime import datetime
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from app.enums import ParticipantRole, ParticipantStatus

if TYPE_CHECKING:
    from app.models.trip import Trip
    from app.models.user import User


class TripParticipant(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    trip_id: int = Field(foreign_key="trip.id")
    user_id: int = Field(foreign_key="user.id")
    role: str = Field(default=ParticipantRole.companion.value)
    status: str = Field(default=ParticipantStatus.pending.value)
    note: str | None = None
    joined_at: datetime = Field(default_factory=datetime.utcnow)

    trip: "Trip" = Relationship(back_populates="participants")
    user: "User" = Relationship(back_populates="participations")
