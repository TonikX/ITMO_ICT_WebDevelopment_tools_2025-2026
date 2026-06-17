"""HTTP-клиент к микросервису парсера."""
import os

import httpx

PARSER_URL = os.getenv("PARSER_URL", "http://parser:8001")
TIMEOUT = 30


def call_parser(url: str) -> dict:
    """Синхронно вызывает parser_service POST /parse и возвращает результат."""
    response = httpx.post(
        f"{PARSER_URL}/parse", json={"url": url}, timeout=TIMEOUT
    )
    response.raise_for_status()
    return response.json()
