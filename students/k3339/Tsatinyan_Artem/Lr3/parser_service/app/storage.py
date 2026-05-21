from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import urlparse

import psycopg2

from app.config import DB_URL

INSERT_BOOK_SQL = """
INSERT INTO books (title, author, description)
VALUES (%s, %s, %s)
RETURNING id
"""


def _domain_from_url(url: str) -> str:
    parsed_url = urlparse(url)
    return parsed_url.netloc or "unknown-source"


def _description(url: str, approach: str) -> str:
    parsed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return f"Parsed by {approach} parser at {parsed_at} from {url}"


def save_page_title(url: str, title: str, approach: str) -> dict[str, str | int]:
    safe_title = (title.strip() or url)[:255]
    author = _domain_from_url(url)[:255]
    description = _description(url, approach)

    with psycopg2.connect(DB_URL) as connection:
        with connection.cursor() as cursor:
            cursor.execute(INSERT_BOOK_SQL, (safe_title, author, description))
            book_id = cursor.fetchone()[0]

    return {
        "book_id": int(book_id),
        "url": url,
        "title": safe_title,
        "author": author,
    }
