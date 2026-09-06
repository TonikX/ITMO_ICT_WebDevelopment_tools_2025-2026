from dataclasses import dataclass
import os

from bs4 import BeautifulSoup
import psycopg

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://finance:finance@localhost:5432/finance")
USER_ID = int(os.getenv("PARSER_USER_ID", "0")) or None


@dataclass(slots=True)
class ParseResult:
    url: str
    title: str
    approach: str


def extract_title(html: str | bytes) -> str:
    title = BeautifulSoup(html, "html.parser").title
    return title.get_text(" ", strip=True) if title else "(без заголовка)"


def save_result(result: ParseResult) -> None:
    # A fresh connection per task is safe for threads and child processes.
    with psycopg.connect(DATABASE_URL) as connection:
        connection.execute(
            "INSERT INTO parsed_pages (user_id, url, title, approach) VALUES (%s, %s, %s, %s)",
            (USER_ID, result.url, result.title, result.approach),
        )


async def save_result_async(result: ParseResult) -> None:
    connection = await psycopg.AsyncConnection.connect(DATABASE_URL)
    try:
        async with connection.cursor() as cursor:
            await cursor.execute(
                "INSERT INTO parsed_pages (user_id, url, title, approach) VALUES (%s, %s, %s, %s)",
                (USER_ID, result.url, result.title, result.approach),
            )
        await connection.commit()
    finally:
        await connection.close()


DEFAULT_URLS = [
    "https://example.com",
    "https://www.python.org",
    "https://fastapi.tiangolo.com",
    "https://docs.python.org/3/library/asyncio.html",
    "https://www.postgresql.org/docs/",
    "https://docs.docker.com/",
]
