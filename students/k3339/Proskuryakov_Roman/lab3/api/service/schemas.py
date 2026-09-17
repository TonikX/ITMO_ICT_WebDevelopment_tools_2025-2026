from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl

from app.schemas.base import ReadSchema


class ParseRequest(BaseModel):
    url: HttpUrl


class BatchParseRequest(BaseModel):
    urls: list[HttpUrl] = Field(min_length=1, max_length=50)


class ParsedPageRead(ReadSchema):
    id: UUID
    url: str
    title: str
    description: str | None
    status_code: int | None
    fetched_at: datetime


class TaskAccepted(BaseModel):
    task_id: str
    state: str = "PENDING"
    status_url: str


class TaskStatus(BaseModel):
    task_id: str
    state: str
    result: dict | list | None = None
    error: str | None = None
