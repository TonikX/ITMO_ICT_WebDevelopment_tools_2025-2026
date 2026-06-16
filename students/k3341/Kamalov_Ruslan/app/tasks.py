from celery import Celery

from app.core.config import get_settings
from app.services.parser_client import parse_url_through_service

settings = get_settings()
celery_app = Celery(
    "bookcrossing_tasks",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)


@celery_app.task(name="parse_url_task")
def parse_url_task(url: str) -> dict[str, object]:
    return parse_url_through_service(url)
