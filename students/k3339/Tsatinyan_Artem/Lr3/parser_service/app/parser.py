from __future__ import annotations

from time import perf_counter
from typing import Any

import httpx

from app.config import HTTP_HEADERS, REQUEST_TIMEOUT_SECONDS
from app.storage import save_page_title
from app.title_parser import extract_title


def parse_and_save(url: str) -> dict[str, Any]:
    started_at = perf_counter()
    with httpx.Client(headers=HTTP_HEADERS, timeout=REQUEST_TIMEOUT_SECONDS) as client:
        response = client.get(url)
        response.raise_for_status()

    title = extract_title(response.text, fallback=url)
    result = save_page_title(url, title, "http-service")
    result["elapsed_seconds"] = round(perf_counter() - started_at, 6)
    return result
