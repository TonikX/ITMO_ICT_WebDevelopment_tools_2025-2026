from __future__ import annotations

import asyncio
from pathlib import Path
from urllib.parse import urlparse

import aiohttp

try:
    from .common import (
        Approach,
        DEFAULT_TIMEOUT,
        build_parser,
        chunked,
        extract_title,
        init_database,
        now,
        parse_urls,
        print_summary,
        save_page_title,
    )
except ImportError:
    from common import (
        Approach,
        DEFAULT_TIMEOUT,
        build_parser,
        chunked,
        extract_title,
        init_database,
        now,
        parse_urls,
        print_summary,
        save_page_title,
    )


APPROACH: Approach = "asyncio"


async def fetch_html(session: aiohttp.ClientSession, url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme == "file":
        return await asyncio.to_thread(Path(parsed.path).read_text, encoding="utf-8")

    async with session.get(url, timeout=DEFAULT_TIMEOUT) as response:
        response.raise_for_status()
        return await response.text()


async def _parse_and_save_with_session(url: str, session: aiohttp.ClientSession) -> int:
    html = await fetch_html(session, url)
    title = extract_title(html)
    page_id = await asyncio.to_thread(save_page_title, url, title, APPROACH)
    print(f"[{APPROACH}] saved page_id={page_id} title={title!r} url={url}")
    return page_id


async def parse_and_save(url: str) -> int:
    async with aiohttp.ClientSession(headers={"User-Agent": "ITMO-LR2-AsyncParser/1.0"}) as session:
        return await _parse_and_save_with_session(url, session)


async def _run_async(urls: list[str], workers: int) -> tuple[int, int, float]:
    init_database()
    started_at = now()

    async with aiohttp.ClientSession(headers={"User-Agent": "ITMO-LR2-AsyncParser/1.0"}) as session:

        async def parse_group(group: list[str]) -> tuple[int, int]:
            saved_count = 0
            error_count = 0
            for url in group:
                try:
                    await _parse_and_save_with_session(url, session)
                except Exception as exc:
                    print(f"[{APPROACH}] failed url={url} error={exc}")
                    error_count += 1
                else:
                    saved_count += 1
            return saved_count, error_count

        counters = await asyncio.gather(*(parse_group(group) for group in chunked(urls, workers)))

    elapsed = now() - started_at
    saved_count = sum(saved for saved, _ in counters)
    error_count = sum(errors for _, errors in counters)
    return saved_count, error_count, elapsed


def run(urls: list[str], workers: int) -> tuple[int, int, float]:
    return asyncio.run(_run_async(urls=urls, workers=workers))


def main() -> None:
    parser = build_parser("Parse pages with asyncio and aiohttp")
    args = parser.parse_args()
    urls = parse_urls(args.urls, args.url_source)
    saved_count, error_count, elapsed = run(urls=urls, workers=args.workers)
    print_summary(APPROACH, len(urls), args.workers, saved_count, error_count, elapsed)


if __name__ == "__main__":
    main()
