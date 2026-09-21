import argparse
import asyncio
from time import perf_counter

import aiohttp

from parsing.common import (
    DEFAULT_WORKERS,
    REQUEST_TIMEOUT,
    URLS,
    USER_AGENT,
    extract_title,
    split_evenly,
)
from parsing.storage import DEFAULT_OWNER_ID, save_page_title


async def parse_and_save(
    url: str, owner_id: int = DEFAULT_OWNER_ID
) -> dict[str, object]:
    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
    async with aiohttp.ClientSession(
        timeout=timeout,
        headers={"User-Agent": USER_AGENT},
    ) as session:
        async with session.get(url) as response:
            response.raise_for_status()
            title = extract_title(await response.text())

    task_id = await asyncio.to_thread(
        save_page_title, url, title, "asyncio", owner_id
    )
    print(f"[asyncio] {url} -> task #{task_id}: {title}")
    return {"url": url, "title": title, "task_id": task_id}


async def _worker(chunk: list[str], owner_id: int) -> list[dict[str, object]]:
    results: list[dict[str, object]] = []
    for url in chunk:
        try:
            results.append(await parse_and_save(url, owner_id))
        except Exception as error:
            print(f"[asyncio] Ошибка для {url}: {error}")
            results.append({"url": url, "error": str(error)})
    return results


async def _run_async(
    urls: list[str], workers: int, owner_id: int
) -> tuple[list[dict[str, object]], float]:
    chunks = split_evenly(urls, workers)
    started = perf_counter()
    groups = await asyncio.gather(*(_worker(chunk, owner_id) for chunk in chunks))
    elapsed = perf_counter() - started
    return [result for group in groups for result in group], elapsed


def run(
    urls: list[str] = URLS,
    workers: int = DEFAULT_WORKERS,
    owner_id: int = DEFAULT_OWNER_ID,
) -> tuple[list[dict[str, object]], float]:
    return asyncio.run(_run_async(urls, workers, owner_id))


def main() -> None:
    parser = argparse.ArgumentParser(description="Парсинг с использованием asyncio")
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    parser.add_argument("--owner-id", type=int, default=DEFAULT_OWNER_ID)
    args = parser.parse_args()
    results, elapsed = run(workers=args.workers, owner_id=args.owner_id)
    successful = sum("task_id" in result for result in results)
    print(f"Успешно: {successful}/{len(results)}. Время: {elapsed:.3f} с")


if __name__ == "__main__":
    main()
