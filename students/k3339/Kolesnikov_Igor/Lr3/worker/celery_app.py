"""Конфигурация Celery: broker и backend через Redis, расписание Celery Beat."""
import os

from celery import Celery

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

celery = Celery(
    "lab3",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["worker.tasks"],
)

celery.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
)

# Периодическая задача (Celery Beat): тестовый парсинг каждые 5 минут.
celery.conf.beat_schedule = {
    "periodic-test-parse-every-5-min": {
        "task": "worker.tasks.periodic_test_parse",
        "schedule": 300.0,
    },
}
