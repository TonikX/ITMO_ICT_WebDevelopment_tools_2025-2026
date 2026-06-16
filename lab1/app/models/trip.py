from datetime import date
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from app.enums import TripStatus
from app.models.links import TripTagLink

if TYPE_CHECKING:
    from app.models.message import Message
    from app.models.participant import TripParticipant
    from app.models.route import RoutePoint
    from app.models.tag import Tag
    from app.models.user import User


class Trip(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str
    origin: str = Field(index=True)
    destination: str = Field(index=True)
    start_date: date
    end_date: date
    duration_days: int | None = None
    description: str | None = None
    status: str = Field(default=TripStatus.planned.value)
    organizer_id: int = Field(foreign_key="user.id")

    organizer: "User" = Relationship(back_populates="trips")
    participants: list["TripParticipant"] = Relationship(
        back_populates="trip",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
    route_points: list["RoutePoint"] = Relationship(
        back_populates="trip",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
    messages: list["Message"] = Relationship(
        back_populates="trip",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
    tags: list["Tag"] = Relationship(
        back_populates="trips", link_model=TripTagLink
    )
