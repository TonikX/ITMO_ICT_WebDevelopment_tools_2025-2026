import httpx

from app.celery_app import celery_app
from app.core.config import PARSER_URL


@celery_app.task(name="parse_url_task")
def parse_url_task(url: str) -> dict:
    parser_endpoint = f"{PARSER_URL.rstrip('/')}/parse"
    with httpx.Client(timeout=60.0) as client:
        response = client.post(parser_endpoint, params={"url": url})
        response.raise_for_status()
        return response.json()
