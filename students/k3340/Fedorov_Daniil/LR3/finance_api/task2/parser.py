import sys
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from sqlmodel import Session


BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(BASE_DIR))

from app.connection import engine, AsyncSessionLocal
from app.models import ParsedPage


URLS = [
    "https://example.com",
    "https://www.python.org",
    "https://docs.python.org/3/",
    "https://fastapi.tiangolo.com/",
    "https://www.postgresql.org/",
    "https://www.sqlalchemy.org/",
]


WORKERS = 3


HEADERS = {
    "User-Agent": "Mozilla/5.0"
}


def split_list(items: list[str], workers: int) -> list[list[str]]:
    """
    Делит список URL на несколько частей.
    Нужно для threading и multiprocessing.
    """
    result = [[] for _ in range(workers)]

    for index, item in enumerate(items):
        result[index % workers].append(item)

    return result


def extract_title(html: str) -> str:
    """
    Достаёт заголовок страницы из HTML.
    """
    soup = BeautifulSoup(html, "html.parser")

    if soup.title and soup.title.string:
        return soup.title.string.strip()[:500]

    return "Без заголовка"


def save_page_sync(url: str, title: str, approach: str) -> None:
    """
    Сохраняет результат парсинга в БД обычным синхронным способом.
    Используется для threading и multiprocessing.
    """
    with Session(engine) as session:
        page = ParsedPage(
            url=url[:500],
            title=title[:500],
            approach=approach
        )

        session.add(page)
        session.commit()


async def save_page_async(url: str, title: str, approach: str) -> None:
    """
    Сохраняет результат парсинга в БД асинхронным способом.
    Используется для async-программы.
    """
    async with AsyncSessionLocal() as session:
        page = ParsedPage(
            url=url[:500],
            title=title[:500],
            approach=approach
        )

        session.add(page)
        await session.commit()



def parse_url_sync(url: str, approach: str = "http_parser") -> dict:
    """
    Полный синхронный парсинг одного URL.

    Функция:
    1. загружает HTML-страницу;
    2. достаёт title;
    3. сохраняет результат в таблицу parsed_pages;
    4. возвращает результат в виде словаря.

    Эта функция будет использоваться:
    - отдельным FastAPI-сервисом парсера;
    - Celery worker;
    - основным FastAPI-приложением через HTTP-вызов parser-service.
    """
    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()

    title = extract_title(response.text)

    save_page_sync(url, title, approach)

    return {
        "url": url,
        "title": title,
        "approach": approach,
        "message": "Parsing completed"
    }