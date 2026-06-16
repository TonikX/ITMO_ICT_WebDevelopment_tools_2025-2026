from datetime import datetime

from pydantic import BaseModel, HttpUrl


class ParseRequest(BaseModel):
    url: HttpUrl


class ParsedPageRead(BaseModel):
    id: int
    url: str
    title: str
    parsed_at: datetime


class ParseTaskResponse(BaseModel):
    task_id: str
    status: str
