from collections.abc import Sequence

import requests
from bs4 import BeautifulSoup

URLS = [
    "https://example.com/",
    "https://www.python.org/",
    "https://fastapi.tiangolo.com/",
    "https://www.postgresql.org/",
    "https://docs.python.org/3/",
    "https://www.sqlalchemy.org/",
]
DEFAULT_WORKERS = 3
REQUEST_TIMEOUT = 20
USER_AGENT = "TimeManagerLab2/1.0"


def split_evenly(items: Sequence[str], parts: int) -> list[list[str]]:
    if parts < 1:
        raise ValueError("Количество исполнителей должно быть положительным")
    parts = min(parts, len(items))
    return [list(items[index::parts]) for index in range(parts)]


def extract_title(html: str) -> str:
    title = BeautifulSoup(html, "html.parser").title
    if title is None:
        return "Страница без заголовка"
    value = title.get_text(" ", strip=True)
    return value or "Страница без заголовка"


def fetch_title(url: str) -> str:
    response = requests.get(
        url,
        timeout=REQUEST_TIMEOUT,
        headers={"User-Agent": USER_AGENT},
    )
    response.raise_for_status()
    return extract_title(response.text)
