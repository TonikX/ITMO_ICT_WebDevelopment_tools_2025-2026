import asyncio
from time import perf_counter

import aiohttp

from Lr2.common.parser_utils import DEFAULT_URLS, ParseResult, extract_title, save_result_async


async def parse_and_save(url: str, session: aiohttp.ClientSession | None = None) -> ParseResult:
    owns_session = session is None
    if owns_session:
        session = aiohttp.ClientSession(headers={"User-Agent": "finance-lab-parser/1.0"})
    assert session is not None
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=15)) as response:
            response.raise_for_status()
            html = await response.text()
        result = ParseResult(url=url, title=extract_title(html), approach="asyncio")
        await save_result_async(result)
        print(result)
        return result
    finally:
        if owns_session:
            await session.close()


async def run(urls: list[str] = DEFAULT_URLS) -> list[ParseResult]:
    async with aiohttp.ClientSession(headers={"User-Agent": "finance-lab-parser/1.0"}) as session:
        return list(await asyncio.gather(*(parse_and_save(url, session) for url in urls)))


if __name__ == "__main__":
    started = perf_counter()
    asyncio.run(run())
    print(f"asyncio parser seconds={perf_counter() - started:.3f}")
