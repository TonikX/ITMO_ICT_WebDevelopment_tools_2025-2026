import argparse
import os

import aiohttp
import requests

from common.bench import report
from common.config import settings
from common.pages import HEADERS, PageData, PageError, extract
from common.storage import save_async, save_sync

DEFAULT_WORKERS = min(6, (os.cpu_count() or 4))


def parse_and_save(url: str) -> PageData | PageError:
    """Скачивает страницу, достаёт заголовок, кладёт в базу и печатает результат."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=settings.request_timeout)
        response.raise_for_status()
        page = extract(url, response.text, response.status_code)
    except Exception as exc:
        return PageError(url, f"{type(exc).__name__}: {exc}")

    record_id = save_sync(page)
    print(f"  [{record_id}] {page.title}")
    return page


async def parse_and_save_async(http: aiohttp.ClientSession, url: str) -> PageData | PageError:
    """То же самое, но на aiohttp и асинхронной сессии SQLAlchemy."""
    try:
        async with http.get(url, headers=HEADERS) as response:
            response.raise_for_status()
            html = await response.text()
            page = extract(url, html, response.status)
    except Exception as exc:
        return PageError(url, f"{type(exc).__name__}: {exc}")

    record_id = await save_async(page)
    print(f"  [{record_id}] {page.title}")
    return page


def parse_chunk(urls: list[str]) -> list[PageData | PageError]:
    """Порция ссылок, доставшаяся одному воркеру."""
    return [parse_and_save(url) for url in urls]


def parse_args(description: str) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        "-w", "--workers", type=int, default=DEFAULT_WORKERS, help="число параллельных воркеров"
    )
    parser.add_argument("--json", action="store_true", help="добавить строку с результатом в JSON")
    return parser.parse_args()


def report_parse(
    title: str, workers: int, results: list[PageData | PageError], elapsed: float
) -> None:
    errors = [item for item in results if isinstance(item, PageError)]

    report(
        title,
        elapsed,
        {
            "Ссылок": len(results),
            "Воркеров": workers,
            "Сохранено": len(results) - len(errors),
            "Ошибок": len(errors),
        },
        lines=[f"{error.url} — {error.reason}" for error in errors],
    )
