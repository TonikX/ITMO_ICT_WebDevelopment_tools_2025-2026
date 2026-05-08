from datetime import datetime

from pydantic import BaseModel, ConfigDict, HttpUrl


class ParseRequest(BaseModel):
    url: HttpUrl


class ParsedPageResponse(BaseModel):
    url: str
    title: str | None
    source: str
    status: str
    error: str | None = None


class ParsedPageRowResponse(ParsedPageResponse):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class QueuedTaskResponse(BaseModel):
    task_id: str
    status: str


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    result: object | None = None
