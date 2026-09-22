import asyncio

import aiohttp

from common.bench import Timer
from common.config import settings
from common.pages import PageData, PageError
from common.storage import dispose_async
from common.urls import URLS, split_evenly

from .core import parse_and_save_async, parse_args, report_parse


async def worker(http: aiohttp.ClientSession, urls: list[str]) -> list[PageData | PageError]:
    results = []
    for url in urls:
        results.append(await parse_and_save_async(http, url))
    return results


async def run(workers: int) -> list[PageData | PageError]:
    chunks = split_evenly(URLS, workers)
    timeout = aiohttp.ClientTimeout(total=settings.request_timeout)

    async with aiohttp.ClientSession(timeout=timeout, trust_env=True) as http:
        collected = await asyncio.gather(*(worker(http, urls) for urls in chunks))

    return [item for chunk in collected for item in chunk]


def main() -> None:
    args = parse_args("Параллельный парсинг страниц через asyncio")

    print(f"Парсим {len(URLS)} ссылок в {args.workers} корутинах...")

    async def entrypoint() -> list[PageData | PageError]:
        try:
            return await run(args.workers)
        finally:
            await dispose_async()

    with Timer() as timer:
        results = asyncio.run(entrypoint())

    report_parse("Задача 2 · asyncio", args.workers, results, timer.elapsed)


if __name__ == "__main__":
    main()
