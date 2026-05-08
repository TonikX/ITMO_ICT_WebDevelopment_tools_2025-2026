import asyncio
import time
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from html.parser import HTMLParser

import httpx

from time_manager_lab2.domain.models import Approach, ParsedPage, ParseResult
from time_manager_lab2.infra.persistence.repository import ParsedPageRepository

DEFAULT_URLS = [
    "https://example.com",
    "https://example.org",
    "https://example.net",
    "https://www.iana.org/help/example-domains",
]


class TitleParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._inside_title = False
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "title":
            self._inside_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._inside_title = False

    def handle_data(self, data: str) -> None:
        if self._inside_title:
            self.parts.append(data.strip())

    @property
    def title(self) -> str | None:
        value = " ".join(part for part in self.parts if part).strip()
        return value or None


def extract_title(html: str) -> str | None:
    parser = TitleParser()
    parser.feed(html)
    return parser.title


def parse_with_threading(
    repository: ParsedPageRepository,
    urls: Sequence[str] = DEFAULT_URLS,
    workers: int = 4,
) -> ParseResult:
    started_at = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as executor:
        pages = list(executor.map(lambda url: fetch_page(url, Approach.threading), urls))
    saved_count = repository.save_many(pages)
    return ParseResult(Approach.threading, saved_count, time.perf_counter() - started_at)


def parse_with_multiprocessing(
    repository: ParsedPageRepository,
    urls: Sequence[str] = DEFAULT_URLS,
    workers: int = 4,
) -> ParseResult:
    started_at = time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as executor:
        pages = list(executor.map(fetch_page_multiprocessing, urls))
    saved_count = repository.save_many(pages)
    return ParseResult(Approach.multiprocessing, saved_count, time.perf_counter() - started_at)


async def parse_with_async(
    repository: ParsedPageRepository,
    urls: Sequence[str] = DEFAULT_URLS,
) -> ParseResult:
    started_at = time.perf_counter()
    async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
        pages = await asyncio.gather(*(fetch_page_async(client, url) for url in urls))
    saved_count = repository.save_many(pages)
    return ParseResult(Approach.async_io, saved_count, time.perf_counter() - started_at)


def fetch_page(url: str, approach: Approach) -> ParsedPage:
    try:
        with httpx.Client(timeout=10.0, follow_redirects=True) as client:
            response = client.get(url)
            response.raise_for_status()
        return ParsedPage(url=url, title=extract_title(response.text), approach=approach, status="ok")
    except httpx.HTTPError as exc:
        return ParsedPage(url=url, title=None, approach=approach, status="error", error=str(exc))


def fetch_page_multiprocessing(url: str) -> ParsedPage:
    return fetch_page(url, Approach.multiprocessing)


async def fetch_page_async(client: httpx.AsyncClient, url: str) -> ParsedPage:
    try:
        response = await client.get(url)
        response.raise_for_status()
        return ParsedPage(url=url, title=extract_title(response.text), approach=Approach.async_io, status="ok")
    except httpx.HTTPError as exc:
        return ParsedPage(url=url, title=None, approach=Approach.async_io, status="error", error=str(exc))
