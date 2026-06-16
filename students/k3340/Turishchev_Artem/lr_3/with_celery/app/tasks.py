from typing import List

import httpx

from celery_app import celery_app
from parser_client import call_parser


@celery_app.task(name="parse_urls_task")
def parse_urls_task(parser_type: str, urls: List[str]) -> dict:
    try:
        return call_parser(parser_type, urls)
    except httpx.HTTPStatusError as exc:
        raise RuntimeError(f"Parser returned {exc.response.status_code}: {exc.response.text}") from exc
    except httpx.RequestError as exc:
        raise RuntimeError(f"Parser service is unavailable: {exc}") from exc
