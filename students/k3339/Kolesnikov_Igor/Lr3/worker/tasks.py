"""Celery-задачи: парсинг URL и периодический тестовый парсинг."""
import os

from parser_service.parser import parse_and_save
from worker.celery_app import celery

PERIODIC_TEST_URL = os.getenv("PERIODIC_TEST_URL", "https://python.org")


@celery.task(name="worker.tasks.parse_url_task")
def parse_url_task(url: str) -> dict:
    """Получает URL, парсит, сохраняет и возвращает результат."""
    return parse_and_save(url)


@celery.task(name="worker.tasks.periodic_test_parse")
def periodic_test_parse() -> dict:
    """Периодическая задача (Celery Beat) — тестовый парсинг каждые 5 минут."""
    return parse_and_save(PERIODIC_TEST_URL)
