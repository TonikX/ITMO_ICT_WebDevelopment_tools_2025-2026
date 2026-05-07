import asyncio
import time

import aiohttp

from parser import URLS, afetch
from saver import ensure_user, save_task

_session = None


async def parse_and_save(url):
    title, description, deadline, priority = await afetch(_session, url)
    save_task(title, description, deadline, priority)
    print(url, "->", title)


async def main():
    global _session
    ensure_user()
    async with aiohttp.ClientSession() as session:
        _session = session

        start_time = time.time()

        await asyncio.gather(*(parse_and_save(url) for url in URLS))

        end_time = time.time()

    print("Time:", end_time - start_time)


if __name__ == "__main__":
    asyncio.run(main())
