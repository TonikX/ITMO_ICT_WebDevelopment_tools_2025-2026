from dataclasses import dataclass

from bs4 import BeautifulSoup

from .config import settings

HEADERS = {"User-Agent": settings.user_agent}

TITLE_LIMIT = 500


@dataclass(slots=True, frozen=True)
class PageData:
    """То, что парсер вытащил со страницы для вставки в БД."""

    url: str
    title: str
    description: str | None
    status_code: int


@dataclass(slots=True, frozen=True)
class PageError:
    """Страница, которую взять не удалось."""

    url: str
    reason: str


def extract(url: str, html: str, status_code: int) -> PageData:
    soup = BeautifulSoup(html, "html.parser")

    title = soup.title.get_text(strip=True) if soup.title else ""
    meta = soup.find("meta", attrs={"name": "description"})
    description = meta.get("content", "").strip() if meta else None

    return PageData(
        url=url,
        title=(title or "Без заголовка")[:TITLE_LIMIT],
        description=description or None,
        status_code=status_code,
    )
