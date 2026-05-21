import os
from datetime import timedelta

from celery import Celery

redis_url = os.getenv("REDIS_URL", "redis://redis:6379/0")
parser_health_interval = int(
    os.getenv("PARSER_HEALTH_CHECK_INTERVAL_SECONDS", "300")
)

celery_app = Celery(
    "teamfinder",
    broker=redis_url,
    backend=redis_url,
    include=["celery_app.tasks"],
)

celery_app.conf.update(
    task_track_started=True,
    result_extended=True,
    beat_schedule={
        "parser-health-check": {
            "task": "check_parser_health",
            "schedule": timedelta(seconds=parser_health_interval),
        },
    },
)
