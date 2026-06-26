"""Вспомогательные функции для парсеров задачи 2."""
import os
import sys

from bs4 import BeautifulSoup

# Добавляем корень Lr2 в путь, чтобы импортировать пакет database.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.connection import ParsedPage, get_session  # noqa: E402


def extract_title(html: str) -> str:
    """Извлекает <title> из HTML."""
    soup = BeautifulSoup(html, "html.parser")
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    return "(no title)"


def save_page(url: str, title: str) -> int:
    """Сохраняет результат парсинга в таблицу parsedpage."""
    with get_session() as session:
        page = ParsedPage(url=url, title=title)
        session.add(page)
        session.commit()
        session.refresh(page)
        return page.id
