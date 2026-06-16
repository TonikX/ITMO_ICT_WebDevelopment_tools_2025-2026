from sqlmodel import Field, SQLModel


class TripTagLink(SQLModel, table=True):
    trip_id: int | None = Field(
        default=None, foreign_key="trip.id", primary_key=True
    )
    tag_id: int | None = Field(
        default=None, foreign_key="tag.id", primary_key=True
    )
