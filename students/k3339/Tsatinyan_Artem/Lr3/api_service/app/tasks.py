from __future__ import annotations

from typing import Any

import httpx
from celery import Celery

from app.core.config import (
    CELERY_BROKER_URL,
    CELERY_RESULT_BACKEND,
    PARSER_REQUEST_TIMEOUT_SECONDS,
    PARSER_SERVICE_URL,
)

celery_app = Celery(
    "bookcrossing_parser_tasks",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
)
celery_app.conf.update(
    accept_content=["json"],
    result_serializer="json",
    task_serializer="json",
    timezone="Europe/Moscow",
    enable_utc=True,
)


@celery_app.task(name="bookcrossing.parse_url")
def parse_url_task(url: str) -> dict[str, Any]:
    with httpx.Client(timeout=PARSER_REQUEST_TIMEOUT_SECONDS) as client:
        response = client.post(f"{PARSER_SERVICE_URL}/parse", json={"url": url})
        response.raise_for_status()
        return response.json()
