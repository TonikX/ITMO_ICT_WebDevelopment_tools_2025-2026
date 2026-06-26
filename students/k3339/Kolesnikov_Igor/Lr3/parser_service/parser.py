"""Логика парсинга: скачивание страницы, извлечение title, сохранение в БД.

Используется и HTTP-сервисом парсера, и Celery-задачей.
"""
import requests
from bs4 import BeautifulSoup

from fastapi_app.database.connection import ParsedPage, get_session

TIMEOUT = 15


def extract_title(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    return "(no title)"


def parse_and_save(url: str) -> dict:
    """Скачивает страницу, извлекает title, сохраняет результат и возвращает его."""
    response = requests.get(url, timeout=TIMEOUT)
    response.raise_for_status()
    title = extract_title(response.text)

    with get_session() as session:
        page = ParsedPage(url=url, title=title)
        session.add(page)
        session.commit()
        session.refresh(page)
        return {
            "id": page.id,
            "url": page.url,
            "title": page.title,
            "created_at": page.created_at.isoformat(),
        }
