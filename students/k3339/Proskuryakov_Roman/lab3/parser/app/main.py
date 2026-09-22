import time

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from .config import settings
from .fetcher import ParserError, http_session, parse_many, parse_one
from .schemas import BatchParseRequest, BatchParseResponse, ParseRequest, ParseResult

app = FastAPI(
    title="Parser Service",
    version="1.0.0",
    summary="Микросервис разбора веб-страниц для Personal Finance API",
)


@app.exception_handler(ParserError)
async def handle_parser_error(_: Request, exc: ParserError) -> JSONResponse:
    """Недоступная страница — это не наша ошибка, а плохой вход: 502, не 500."""
    return JSONResponse(status_code=status.HTTP_502_BAD_GATEWAY, content={"detail": str(exc)})


@app.get("/health", tags=["Service"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/parse", response_model=ParseResult, tags=["Parser"])
async def parse(data: ParseRequest) -> ParseResult:
    async with http_session() as session:
        return await parse_one(session, str(data.url))


@app.post("/parse/batch", response_model=BatchParseResponse, tags=["Parser"])
async def parse_batch(data: BatchParseRequest) -> BatchParseResponse:
    """Пачка ссылок за один запрос — не более `max_concurrency` одновременно."""
    started = time.perf_counter()
    parsed, failed = await parse_many([str(url) for url in data.urls])
    return BatchParseResponse(
        parsed=parsed, failed=failed, elapsed=round(time.perf_counter() - started, 3)
    )


@app.get("/settings", tags=["Service"])
async def show_settings() -> dict[str, float | int | str]:
    """Пригодится, чтобы убедиться, что контейнер поднялся с нужными настройками."""
    return {
        "request_timeout": settings.request_timeout,
        "max_concurrency": settings.max_concurrency,
        "user_agent": settings.user_agent,
    }
