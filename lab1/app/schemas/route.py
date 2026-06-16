from datetime import date

from sqlmodel import SQLModel


class RoutePointBase(SQLModel):
    order_index: int
    place: str
    arrival_date: date | None = None
    note: str | None = None


class RoutePointCreate(RoutePointBase):
    pass


class RoutePointUpdate(SQLModel):
    order_index: int | None = None
    place: str | None = None
    arrival_date: date | None = None
    note: str | None = None


class RoutePointRead(RoutePointBase):
    id: int
    trip_id: int
