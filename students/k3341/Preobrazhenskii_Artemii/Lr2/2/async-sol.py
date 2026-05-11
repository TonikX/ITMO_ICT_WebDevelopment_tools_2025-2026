import asyncio
import time

import aiohttp
import asyncpg

from config import DATABASE_URL, URLS, USER_ID
from parser import load_html_async

http_session = None
db_pool = None


async def parse_and_save(url: str):
    title = await load_html_async(http_session, url)
    async with db_pool.acquire() as connection:
        await connection.execute(
            """
            insert into tasks (user_id, title)
            values ($1, $2)
            """,
            USER_ID,
            title,
        )
    print(url, "->", title)


async def worker(part: list[str]):
    await asyncio.gather(*(parse_and_save(url) for url in part))


async def main():
    global http_session, db_pool
    start = time.perf_counter()
    db_pool = await asyncpg.create_pool(dsn=DATABASE_URL, min_size=1, max_size=4)
    async with aiohttp.ClientSession() as session:
        http_session = session
        await asyncio.gather(
            worker(URLS[0:3]),
            worker(URLS[3:6]),
            worker(URLS[6:9]),
        )
    await db_pool.close()
    print("Time:", round(time.perf_counter() - start, 4))


if __name__ == "__main__":
    asyncio.run(main())
