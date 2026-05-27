from datetime import datetime

import psycopg2
import requests
from bs4 import BeautifulSoup

from config import DB_URL


def extract_title(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    return "No title"


def detect_tag_column(conn) -> str:
    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT column_name
            FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = 'tag'
            """
        )
        cols = {row[0] for row in cursor.fetchall()}
    if "name" in cols:
        return "name"
    if "title" in cols:
        return "title"

    fallback = sorted(col for col in cols if col != "id")
    if fallback:
        return fallback[0]

    with conn.cursor() as cursor:
        cursor.execute("ALTER TABLE tag ADD COLUMN name VARCHAR(255)")
    conn.commit()
    return "name"


def parse_url_and_save(url: str, db_url: str | None = None) -> dict:
    connection_url = db_url or DB_URL
    response = requests.get(url, timeout=15)
    response.raise_for_status()

    title = extract_title(response.text)
    slug = f"lr3-{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}"
    tag_value = (title[:200] + " " + slug).strip()[:255]

    conn = psycopg2.connect(connection_url)
    try:
        tag_column = detect_tag_column(conn)
        with conn.cursor() as cursor:
            cursor.execute(f"INSERT INTO tag ({tag_column}) VALUES (%s) RETURNING id", (tag_value,))
            tag_id = cursor.fetchone()[0]
        conn.commit()
    finally:
        conn.close()

    return {
        "message": "Parsing completed",
        "url": url,
        "title": title,
        "tag_value": tag_value,
        "tag_id": tag_id,
    }
