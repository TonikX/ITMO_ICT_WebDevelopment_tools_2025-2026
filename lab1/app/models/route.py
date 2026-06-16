from datetime import date
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.trip import Trip


class RoutePoint(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    trip_id: int = Field(foreign_key="trip.id")
    order_index: int
    place: str
    arrival_date: date | None = None
    note: str | None = None

    trip: "Trip" = Relationship(back_populates="route_points")
