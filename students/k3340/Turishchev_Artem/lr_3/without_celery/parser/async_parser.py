import asyncio
import time

import aiohttp

from parser_utils import chunk_urls, extract_title, save_parsed_page

PARSER_TYPE = "async"
REQUEST_TIMEOUT_SECONDS = 10


async def _load_html(session: aiohttp.ClientSession, url: str) -> str:
    async with session.get(url, timeout=REQUEST_TIMEOUT_SECONDS) as response:
        response.raise_for_status()
        return await response.text(errors="replace")


async def parse_and_save(url: str) -> dict:
    try:
        async with aiohttp.ClientSession(headers={"User-Agent": "Mozilla/5.0"}) as http_session:
            title = extract_title(await _load_html(http_session, url))

        result = save_parsed_page(url, title, PARSER_TYPE)
        print(f"[{PARSER_TYPE}] {url} -> {title}")
        return result
    except Exception as exc:
        error = str(exc)
        result = save_parsed_page(url, f"ERROR: {error}"[:255], PARSER_TYPE)
        result["error"] = error
        print(f"[{PARSER_TYPE}] {url} -> ERROR: {error}")
        return result


async def _parse_chunk(urls: list[str]) -> list[dict]:
    return await asyncio.gather(*(parse_and_save(url) for url in urls))


async def run_async_parsing(urls: list[str]) -> dict:
    started_at = time.perf_counter()
    chunk_results = await asyncio.gather(*(_parse_chunk(chunk) for chunk in chunk_urls(urls)))
    results = [result for chunk in chunk_results for result in chunk]

    return {
        "parser_type": PARSER_TYPE,
        "elapsed_seconds": round(time.perf_counter() - started_at, 4),
        "results": results,
    }
