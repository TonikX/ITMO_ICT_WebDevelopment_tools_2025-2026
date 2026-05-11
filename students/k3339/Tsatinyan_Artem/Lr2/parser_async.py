from __future__ import annotations

import argparse
import asyncio
from time import perf_counter
from typing import Any

import aiohttp
import asyncpg

from lab2_common.config import HTTP_HEADERS, REQUEST_TIMEOUT
from lab2_common.db import create_pool, save_page_title
from lab2_common.page_title import extract_title
from lab2_common.urls import DEFAULT_URLS


async def _fetch_html(session: aiohttp.ClientSession, url: str) -> str:
    async with session.get(url) as response:
        response.raise_for_status()
        return await response.text()


async def parse_and_save(
    url: str,
    session: aiohttp.ClientSession | None = None,
    pool: asyncpg.Pool | None = None,
    save_to_db: bool = True,
) -> dict[str, Any]:
    owns_session = session is None

    if session is None:
        timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
        session = aiohttp.ClientSession(
            headers=HTTP_HEADERS,
            timeout=timeout,
            raise_for_status=False,
        )

    try:
        html = await _fetch_html(session, url)
        title = extract_title(html, fallback=url)

        if save_to_db:
            result = await save_page_title(url, title, "asyncio", pool=pool)
        else:
            result = {"book_id": None, "url": url, "title": title}

        print(f"[asyncio] saved book_id={result['book_id']} title={result['title']}")
        return result
    finally:
        if owns_session:
            await session.close()


async def run_async(
    urls: list[str],
    workers: int,
    save_to_db: bool = True,
) -> tuple[list[dict[str, Any]], float]:
    if workers < 1:
        raise ValueError("workers must be greater than zero")

    started_at = perf_counter()
    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
    connector = aiohttp.TCPConnector(limit=workers)
    pool = await create_pool(max_size=workers) if save_to_db else None

    try:
        async with aiohttp.ClientSession(
            headers=HTTP_HEADERS,
            timeout=timeout,
            connector=connector,
        ) as session:
            semaphore = asyncio.Semaphore(workers)

            async def guarded_parse(url: str) -> dict[str, Any]:
                async with semaphore:
                    try:
                        return await parse_and_save(
                            url,
                            session=session,
                            pool=pool,
                            save_to_db=save_to_db,
                        )
                    except Exception as exc:
                        return {"url": url, "error": repr(exc)}

            results = await asyncio.gather(*(guarded_parse(url) for url in urls))
    finally:
        if pool is not None:
            await pool.close()

    return list(results), perf_counter() - started_at


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse pages using asyncio and aiohttp.")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--url", dest="urls", action="append")
    parser.add_argument("--dry-run", action="store_true", help="Parse pages without saving to DB.")
    args = parser.parse_args()

    urls = args.urls or DEFAULT_URLS
    results, elapsed = asyncio.run(
        run_async(urls, args.workers, save_to_db=not args.dry_run),
    )
    errors_count = sum(1 for result in results if "error" in result)

    print(f"Approach: asyncio")
    print(f"URLs: {len(urls)}")
    print(f"Saved: {len(results) - errors_count}")
    print(f"Errors: {errors_count}")
    for result in results:
        if "error" in result:
            print(f"Error for {result['url']}: {result['error']}")
    print(f"Elapsed: {elapsed:.6f} seconds")


if __name__ == "__main__":
    main()
