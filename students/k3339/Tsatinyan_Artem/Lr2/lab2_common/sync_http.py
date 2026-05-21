from __future__ import annotations

import httpx

from lab2_common.config import HTTP_HEADERS, REQUEST_TIMEOUT


def fetch_html_sync(url: str) -> str:
    with httpx.Client(
        headers=HTTP_HEADERS,
        timeout=REQUEST_TIMEOUT,
        follow_redirects=True,
    ) as client:
        response = client.get(url)
        response.raise_for_status()
        return response.text

