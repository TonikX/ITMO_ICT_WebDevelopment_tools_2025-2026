import re
import sqlite3
import time
from html.parser import HTMLParser
from pathlib import Path

import aiosqlite


DEFAULT_URLS = [
    "https://example.com",
    "https://www.python.org",
    "https://docs.python.org/3/",
    "https://fastapi.tiangolo.com/",
    "https://www.postgresql.org/",
    "https://www.sqlite.org/index.html",
]

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "lab2_pages.sqlite3"


class TitleParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._inside_title = False
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "title":
            self._inside_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._inside_title = False

    def handle_data(self, data: str) -> None:
        if self._inside_title:
            self._parts.append(data)

    @property
    def title(self) -> str:
        return re.sub(r"\s+", " ", "".join(self._parts)).strip()


def extract_title(html: str) -> str:
    parser = TitleParser()
    parser.feed(html)
    return parser.title or "Untitled page"


def init_db() -> Path:
    path = DEFAULT_DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS interests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL
            )
            """
        )
        connection.commit()

    return path


def save_title(url: str, title: str) -> float:
    path = init_db()

    started_at = time.perf_counter()
    with sqlite3.connect(path, timeout=30) as connection:
        connection.execute(
            "INSERT INTO interests (name, description) VALUES (?, ?)",
            (title[:255], f"Parsed from {url}"),
        )
        connection.commit()
    return time.perf_counter() - started_at


async def init_db_async() -> Path:
    path = DEFAULT_DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)

    async with aiosqlite.connect(path) as connection:
        await connection.execute(
            """
            CREATE TABLE IF NOT EXISTS interests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL
            )
            """
        )
        await connection.commit()

    return path


async def save_title_async(url: str, title: str) -> float:
    path = await init_db_async()

    started_at = time.perf_counter()
    async with aiosqlite.connect(path) as connection:
        await connection.execute(
            "INSERT INTO interests (name, description) VALUES (?, ?)",
            (title[:255], f"Parsed from {url}"),
        )
        await connection.commit()
    return time.perf_counter() - started_at
