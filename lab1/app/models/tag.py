from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from app.models.links import TripTagLink

if TYPE_CHECKING:
    from app.models.trip import Trip


class Tag(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)

    trips: list["Trip"] = Relationship(
        back_populates="tags", link_model=TripTagLink
    )
