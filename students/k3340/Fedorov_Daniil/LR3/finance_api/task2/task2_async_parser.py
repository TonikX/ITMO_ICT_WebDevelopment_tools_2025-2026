import asyncio
import time

import aiohttp

from parser import (
    URLS,
    HEADERS,
    extract_title,
    save_page_async,
)


APPROACH = "async"


async def parse_and_save(url: str, session: aiohttp.ClientSession) -> None:
    """
    Асинхронно загружает страницу, достаёт title и сохраняет результат в БД.
    """
    try:
        async with session.get(url, timeout=10) as response:
            response.raise_for_status()
            html = await response.text()

        title = extract_title(html)
        await save_page_async(url, title, APPROACH)


    except Exception as error:
        print(f"[{APPROACH}] Ошибка при обработке {url}: {error}")


async def main_async() -> None:
    start_time = time.perf_counter()

    async with aiohttp.ClientSession(headers=HEADERS) as session:
        tasks = [
            parse_and_save(url, session)
            for url in URLS
        ]

        await asyncio.gather(*tasks)

    end_time = time.perf_counter()
    duration = end_time - start_time

    print(f"Время выполнения async: {duration:.4f} секунд")


if __name__ == "__main__":
    asyncio.run(main_async())