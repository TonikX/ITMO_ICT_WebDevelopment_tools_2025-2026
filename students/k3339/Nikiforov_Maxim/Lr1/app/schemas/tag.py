from datetime import datetime

from pydantic import Field

from app.schemas.common import ORMModel


class TagCreate(ORMModel):
    name: str = Field(min_length=1, max_length=50)


class TagUpdate(ORMModel):
    name: str = Field(min_length=1, max_length=50)


class TagRead(ORMModel):
    id: int
    user_id: int
    name: str


class TagLinkInput(ORMModel):
    tag_id: int
    note: str | None = Field(default=None, max_length=500)


class TagLinkRead(ORMModel):
    note: str | None
    tagged_at: datetime
    tag: TagRead
