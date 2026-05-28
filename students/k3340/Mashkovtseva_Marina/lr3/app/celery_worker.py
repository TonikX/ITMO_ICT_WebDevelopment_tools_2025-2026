from celery import Celery

from app.parser_client import send_to_parser

celery = Celery(
    "tasks",
    broker="redis://redis:6379/0"
)


@celery.task
def parse_task(url: str):

    result = send_to_parser(url)

    return result