import asyncio
import time
from collections.abc import AsyncIterator, Sequence
from contextlib import asynccontextmanager

import aiohttp
from bs4 import BeautifulSoup

from .config import settings
from .schemas import ParseFailure, ParseResult


class ParserError(Exception):
    """Страницу не удалось получить или разобрать."""


@asynccontextmanager
async def http_session() -> AsyncIterator[aiohttp.ClientSession]:
    """Одна сессия на пачку запросов: она переиспользует TCP-соединения."""
    timeout = aiohttp.ClientTimeout(total=settings.request_timeout)
    headers = {"User-Agent": settings.user_agent}
    async with aiohttp.ClientSession(timeout=timeout, headers=headers, trust_env=True) as session:
        yield session


def extract(url: str, html: str, status_code: int, elapsed: float) -> ParseResult:
    """Заголовок и meta-описание страницы."""
    soup = BeautifulSoup(html, "html.parser")

    title = soup.title.get_text(strip=True) if soup.title else ""
    meta = soup.find("meta", attrs={"name": "description"})
    description = meta.get("content", "").strip() if meta else None

    return ParseResult(
        url=url,
        title=(title or "Без заголовка")[: settings.title_limit],
        description=description or None,
        status_code=status_code,
        elapsed=round(elapsed, 3),
    )


async def parse_one(session: aiohttp.ClientSession, url: str) -> ParseResult:
    """Скачивает страницу и разбирает её. Любая неудача — ParserError."""
    started = time.perf_counter()
    try:
        async with session.get(url) as response:
            response.raise_for_status()
            html = await response.text()
            status_code = response.status
    except Exception as exc:
        raise ParserError(f"{type(exc).__name__}: {exc}") from exc

    return extract(url, html, status_code, time.perf_counter() - started)


async def parse_many(urls: Sequence[str]) -> tuple[list[ParseResult], list[ParseFailure]]:
    """Пачка ссылок разом. Семафор не даёт открыть слишком много соединений сразу."""
    semaphore = asyncio.Semaphore(settings.max_concurrency)

    async def guarded(session: aiohttp.ClientSession, url: str) -> ParseResult:
        async with semaphore:
            return await parse_one(session, url)

    async with http_session() as session:
        outcomes = await asyncio.gather(
            *(guarded(session, url) for url in urls), return_exceptions=True
        )

    parsed: list[ParseResult] = []
    failed: list[ParseFailure] = []
    for url, outcome in zip(urls, outcomes, strict=True):
        if isinstance(outcome, ParseResult):
            parsed.append(outcome)
        else:
            failed.append(ParseFailure(url=url, error=str(outcome)))
    return parsed, failed
