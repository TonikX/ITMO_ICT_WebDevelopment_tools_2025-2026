from typing import Optional

from pydantic import BaseModel


class ParseRequest(BaseModel):
    url: str


class ParseResponse(BaseModel):
    url: str
    title: str
    interest_id: int


class ParseTaskResponse(BaseModel):
    task_id: str
    status: str


class ParseTaskResult(BaseModel):
    task_id: str
    status: str
    result: Optional[dict] = None
    error: Optional[str] = None
