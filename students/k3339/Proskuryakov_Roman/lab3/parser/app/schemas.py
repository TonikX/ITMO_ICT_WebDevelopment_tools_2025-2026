from pydantic import BaseModel, Field, HttpUrl


class ParseRequest(BaseModel):
    url: HttpUrl


class BatchParseRequest(BaseModel):
    urls: list[HttpUrl] = Field(min_length=1, max_length=50)


class ParseResult(BaseModel):
    """Что сервис вытащил со страницы. Сохранять это — дело вызывающей стороны."""

    url: str
    title: str
    description: str | None = None
    status_code: int
    elapsed: float = Field(description="Сколько заняли загрузка и разбор, секунд")


class ParseFailure(BaseModel):
    url: str
    error: str


class BatchParseResponse(BaseModel):
    parsed: list[ParseResult]
    failed: list[ParseFailure]
    elapsed: float
