import asyncio
import time

import aiohttp
from sqlmodel import Session

from database import engine
from models import ParsedPage
from parser_utils import chunk_urls, ensure_parsed_pages_table, extract_title

PARSER_TYPE = "async"
REQUEST_TIMEOUT_SECONDS = 10


async def _load_html(session: aiohttp.ClientSession, url: str) -> str:
    async with session.get(url, timeout=REQUEST_TIMEOUT_SECONDS) as response:
        response.raise_for_status()
        return await response.text(errors="replace")


async def parse_and_save(url: str) -> dict:
    try:
        async with aiohttp.ClientSession(headers={"User-Agent": "Mozilla/5.0"}) as http_session:
            html = await _load_html(http_session, url)

        title = extract_title(html)
        with Session(engine) as db_session:
            parsed_page = ParsedPage(url=url, title=title, parser_type=PARSER_TYPE)
            db_session.add(parsed_page)
            db_session.commit()
            db_session.refresh(parsed_page)

        print(f"[{PARSER_TYPE}] {url} -> {title}")
        return parsed_page.model_dump()
    except Exception as exc:
        error = str(exc)
        print(f"[{PARSER_TYPE}] {url} -> ERROR: {error}")
        return {"url": url, "title": None, "parser_type": PARSER_TYPE, "error": error}


async def _parse_chunk(urls: list[str]) -> list[dict]:
    return await asyncio.gather(*(parse_and_save(url) for url in urls))


async def run_async_parsing(urls: list[str]) -> dict:
    ensure_parsed_pages_table()
    started_at = time.perf_counter()
    chunk_results = await asyncio.gather(*(_parse_chunk(chunk) for chunk in chunk_urls(urls)))
    results = [result for chunk in chunk_results for result in chunk]

    return {
        "parser_type": PARSER_TYPE,
        "elapsed_seconds": round(time.perf_counter() - started_at, 4),
        "results": results,
    }
