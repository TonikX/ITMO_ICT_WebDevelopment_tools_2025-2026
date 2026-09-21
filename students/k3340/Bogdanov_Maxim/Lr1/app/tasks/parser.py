from celery import Celery

from app.core.config import settings
from app.schemas.parser import ParseRequest, ParseResponse
from app.services.parser_client import call_parser_service


celery_app = Celery(
    "finance_parser",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)
celery_app.conf.update(
    task_track_started=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
)


@celery_app.task(name="finance_parser.parse_url")
def parse_url_task(url: str) -> dict:
    payload = ParseRequest(url=url)
    result = ParseResponse.model_validate(call_parser_service(payload))
    return result.model_dump()
