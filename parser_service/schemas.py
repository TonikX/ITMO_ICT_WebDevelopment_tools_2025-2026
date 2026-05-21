from pydantic import BaseModel, HttpUrl


class ParseRequest(BaseModel):
    url: HttpUrl


class ParseResponse(BaseModel):
    message: str
    url: str
    title: str
    page_id: int
