from typing import Any

import httpx

from app.core.exceptions import AppError

from .config import settings


class ParserUnavailableError(AppError):
    status_code = 502
    message = "Parser service is unavailable"


def _endpoint(path: str) -> str:
    return str(settings.parser_url).rstrip("/") + path


def _unwrap(response: httpx.Response) -> Any:
    """Ответ парсера -> данные, а его ошибка -> наша доменная ошибка."""
    if response.is_success:
        return response.json()

    detail = "no details"
    try:
        detail = response.json().get("detail", detail)
    except ValueError:
        detail = response.text[:200] or detail
    raise ParserUnavailableError(f"Parser returned {response.status_code}: {detail}")


async def parse(url: str) -> dict[str, Any]:
    """Разобрать одну страницу. Используется эндпоинтом POST /parser/run."""
    try:
        async with httpx.AsyncClient(timeout=settings.parser_timeout) as client:
            response = await client.post(_endpoint("/parse"), json={"url": url})
    except httpx.HTTPError as exc:
        raise ParserUnavailableError(f"Parser is not reachable: {exc}") from exc
    return _unwrap(response)


def parse_batch_sync(urls: list[str]) -> dict[str, Any]:
    """То же самое пачкой и синхронно — из задачи Celery."""
    try:
        with httpx.Client(timeout=settings.parser_timeout) as client:
            response = client.post(_endpoint("/parse/batch"), json={"urls": urls})
    except httpx.HTTPError as exc:
        raise ParserUnavailableError(f"Parser is not reachable: {exc}") from exc
    return _unwrap(response)
