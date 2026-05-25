import os
from celery import Celery

from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

celery_app = Celery(
    "hackathon_tasks",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["celery_tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Europe/Moscow",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,
    task_soft_time_limit=25 * 60,
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=100,
    broker_connection_retry_on_startup=True,
)

celery_app.conf.task_routes = {
    "celery_tasks.parse_url_task": {"queue": "parsing"},
    "celery_tasks.health_check_task": {"queue": "default"},
    "celery_tasks.batch_parse_task": {"queue": "parsing"},
}

celery_app.conf.beat_schedule = {
    "health-check-every-2-min": {
        "task": "celery_tasks.health_check_task",
        "schedule": 120.0,
        "options": {"queue": "default"},
    },
}