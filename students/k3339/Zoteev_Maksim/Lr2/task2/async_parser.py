import argparse
import asyncio
import time

import aiohttp

from common import DEFAULT_URLS, extract_title, init_db_async, save_title_async


async def fetch_html(session: aiohttp.ClientSession, url: str) -> str:
    async with session.get(url, timeout=20) as response:
        response.raise_for_status()
        return await response.text(errors="replace")


async def parse_and_save(url: str, session: aiohttp.ClientSession) -> tuple[str, str]:
    html = await fetch_html(session, url)
    title = extract_title(html)
    db_elapsed = await save_title_async(url, title)
    print(f"{url} -> {title}")
    return url, title, db_elapsed


async def run(urls: list[str]) -> float:
    await init_db_async()
    started_at = time.perf_counter()

    headers = {"User-Agent": "Mozilla/5.0"}
    async with aiohttp.ClientSession(headers=headers) as session:
        results = await asyncio.gather(*(parse_and_save(url, session) for url in urls))

    elapsed = time.perf_counter() - started_at
    db_elapsed = sum(result[2] for result in results)
    print(f"db_elapsed={db_elapsed:.6f}s")
    return elapsed


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse pages with asyncio and aiohttp")
    parser.add_argument("urls", nargs="*", default=DEFAULT_URLS)
    args = parser.parse_args()

    elapsed = asyncio.run(run(args.urls))
    print(f"elapsed={elapsed:.6f}s")


if __name__ == "__main__":
    main()
