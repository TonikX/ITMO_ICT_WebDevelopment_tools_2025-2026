from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import urlparse

import asyncpg

from lab2_common.config import asyncpg_dsn

CREATE_BOOKS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS books (
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    description TEXT NOT NULL,
    id SERIAL PRIMARY KEY
)
"""

INSERT_BOOK_SQL = """
INSERT INTO books (title, author, description)
VALUES ($1, $2, $3)
RETURNING id
"""


def _domain_from_url(url: str) -> str:
    parsed_url = urlparse(url)
    return parsed_url.netloc or "unknown-source"


def _description(url: str, approach: str) -> str:
    parsed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return f"Parsed by {approach} parser at {parsed_at} from {url}"


async def create_pool(max_size: int = 5) -> asyncpg.Pool:
    pool = await asyncpg.create_pool(
        dsn=asyncpg_dsn(),
        min_size=1,
        max_size=max(1, max_size),
    )
    await ensure_books_table(pool)
    return pool


async def ensure_books_table(connection_or_pool: asyncpg.Connection | asyncpg.Pool) -> None:
    await connection_or_pool.execute(CREATE_BOOKS_TABLE_SQL)


async def save_page_title(
    url: str,
    title: str,
    approach: str,
    pool: asyncpg.Pool | None = None,
) -> dict[str, str | int]:
    safe_title = (title.strip() or url)[:255]
    author = _domain_from_url(url)[:255]
    description = _description(url, approach)

    if pool is not None:
        book_id = await pool.fetchval(INSERT_BOOK_SQL, safe_title, author, description)
    else:
        connection = await asyncpg.connect(dsn=asyncpg_dsn())
        try:
            await ensure_books_table(connection)
            book_id = await connection.fetchval(
                INSERT_BOOK_SQL,
                safe_title,
                author,
                description,
            )
        finally:
            await connection.close()

    return {
        "book_id": int(book_id),
        "url": url,
        "title": safe_title,
        "author": author,
    }

