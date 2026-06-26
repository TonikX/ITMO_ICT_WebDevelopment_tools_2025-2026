"""Задача 2: парсер на aiohttp + asyncio."""
import asyncio
import time

import aiohttp

from common import extract_title, save_page
from urls import URLS

TIMEOUT = 15


async def parse_and_save(url: str, session: aiohttp.ClientSession) -> None:
    """Скачивает страницу, извлекает title, сохраняет в БД и печатает результат."""
    try:
        async with session.get(url) as response:
            html = await response.text()
        title = extract_title(html)
        # запись в БД синхронная — выносим в поток, чтобы не блокировать loop
        page_id = await asyncio.to_thread(save_page, url, title)
        print(f"[asyncio] #{page_id} {url} -> {title}")
    except Exception as exc:  # noqa: BLE001
        print(f"[asyncio] ERROR {url}: {exc}")


async def parse_all(urls: list[str]) -> None:
    timeout = aiohttp.ClientTimeout(total=TIMEOUT)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        await asyncio.gather(*(parse_and_save(url, session) for url in urls))


def run(urls: list[str] = URLS) -> float:
    """Запускает асинхронный парсинг и замеряет общее время."""
    start_time = time.perf_counter()
    asyncio.run(parse_all(urls))
    return time.perf_counter() - start_time


if __name__ == "__main__":
    elapsed = run()
    print(f"\n[asyncio] total time = {elapsed:.4f} s for {len(URLS)} urls")
