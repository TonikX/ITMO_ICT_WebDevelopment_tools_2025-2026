from pydantic import BaseModel, HttpUrl


class ParseRequest(BaseModel):
    url: HttpUrl


class ParseAccepted(BaseModel):
    task_id: str
    status: str
