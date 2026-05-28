import asyncio
import aiohttp
from bs4 import BeautifulSoup
from db_manager import db


class AsyncParser:
    def __init__(self, urls, max_concurrent=10):
        self.urls = urls
        self.max_concurrent = max_concurrent
        self.results = []

    async def parse_and_save(self, session, url):
        try:
            print(f"[Async] Начало парсинга: {url}")
            async with session.get(url, timeout=10) as response:
                html = await response.text()

                soup = BeautifulSoup(html, 'lxml')
                title = soup.title.string.strip() if soup.title else "No title"

                if await db.save_page_async(url, title):
                    self.results.append((url, title))
                    print(f"[Async] Успешно: {url} -> {title}")
        except Exception as e:
            print(f"[Async] Ошибка {url}: {e}")

    async def run(self):
        await db.create_tables_async()

        connector = aiohttp.TCPConnector(limit=self.max_concurrent)
        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = [self.parse_and_save(session, url) for url in self.urls]
            await asyncio.gather(*tasks)

        return self.results


async def main_async(urls):
    parser = AsyncParser(urls)
    return await parser.run()