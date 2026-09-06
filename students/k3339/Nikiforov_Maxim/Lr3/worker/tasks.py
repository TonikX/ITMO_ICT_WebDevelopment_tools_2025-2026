import os

import psycopg
import requests

from parser.service import DATABASE_URL, parse_and_save
from worker.celery_app import celery_app


@celery_app.task(
    name="worker.tasks.parse_url",
    autoretry_for=(OSError, requests.RequestException),
    retry_backoff=True,
    retry_jitter=True,
    max_retries=3,
)
def parse_url_task(url: str) -> dict[str, str]:
    return parse_and_save(url, "celery").to_dict()


@celery_app.task(name="worker.tasks.parse_scheduled_pages")
def parse_scheduled_pages() -> dict[str, int]:
    urls = [url.strip() for url in os.getenv("PERIODIC_URLS", "https://example.com").split(",") if url.strip()]
    for url in urls:
        parse_url_task.delay(url)
    return {"scheduled": len(urls)}


@celery_app.task(name="worker.tasks.delete_old_results")
def delete_old_results() -> dict[str, int]:
    with psycopg.connect(DATABASE_URL) as connection:
        cursor = connection.execute(
            "DELETE FROM parsed_pages WHERE fetched_at < NOW() - INTERVAL '30 days'"
        )
        return {"deleted": cursor.rowcount}
