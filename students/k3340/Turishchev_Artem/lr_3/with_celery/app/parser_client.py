import os
from typing import List

import httpx


PARSER_URLS = {
    "threading": os.getenv("THREADING_PARSER_URL", "http://threading-parser:8001/parse"),
    "multiprocessing": os.getenv("MULTIPROCESSING_PARSER_URL", "http://multiprocessing-parser:8001/parse"),
    "async": os.getenv("ASYNC_PARSER_URL", "http://async-parser:8001/parse"),
}


def get_parser_url(parser_type: str) -> str:
    if parser_type not in PARSER_URLS:
        allowed = ", ".join(PARSER_URLS)
        raise ValueError(f"Unknown parser type: {parser_type}. Allowed values: {allowed}")
    return PARSER_URLS[parser_type]


def call_parser(parser_type: str, urls: List[str]) -> dict:
    parser_url = get_parser_url(parser_type)
    with httpx.Client(timeout=60.0) as client:
        response = client.post(parser_url, json={"urls": urls})
        response.raise_for_status()
        return response.json()
