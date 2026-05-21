import os

import httpx

from celery_app.celery import celery_app


@celery_app.task(name="parse_url")
def parse_url_task(url: str) -> dict:
    parser_url = os.getenv("PARSER_URL", "http://parser:8001")
    endpoint = f"{parser_url.rstrip('/')}/parse"
    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(endpoint, json={"url": url})
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as exc:
        detail = exc.response.text
        try:
            body = exc.response.json()
            if isinstance(body, dict) and "detail" in body:
                detail = body["detail"]
        except ValueError:
            pass
        raise RuntimeError(str(detail)) from exc
    except httpx.RequestError as exc:
        raise RuntimeError(str(exc)) from exc


@celery_app.task(name="check_parser_health")
def check_parser_health() -> dict:
    parser_url = os.getenv("PARSER_URL", "http://parser:8001")
    health_url = f"{parser_url.rstrip('/')}/docs"
    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(health_url)
            response.raise_for_status()
        return {
            "parser": parser_url,
            "status": "ok",
            "http_status": response.status_code,
        }
    except httpx.HTTPError as exc:
        return {
            "parser": parser_url,
            "status": "unavailable",
            "error": str(exc),
        }
