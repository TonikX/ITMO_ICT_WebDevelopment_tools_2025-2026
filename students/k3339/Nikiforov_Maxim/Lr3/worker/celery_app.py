import os

from celery import Celery
from celery.schedules import crontab

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

celery_app = Celery(
    "finance_parser",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["worker.tasks"],
)
celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_track_started=True,
    result_expires=3600,
    timezone="Europe/Moscow",
    beat_schedule={
        "parse-scheduled-pages-hourly": {
            "task": "worker.tasks.parse_scheduled_pages",
            "schedule": crontab(minute=0),
        },
        "delete-old-parser-results-nightly": {
            "task": "worker.tasks.delete_old_results",
            "schedule": crontab(hour=3, minute=0),
        },
    },
)
