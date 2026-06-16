import asyncio
from pathlib import Path
import sys
from time import perf_counter

import aiohttp
from bs4 import BeautifulSoup
from sqlmodel import Session

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.db.session import engine, init_db
from app.models.parsed_page import ParsedPage
from concurrency.parser_common import URLS


def extract_title(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    return "Untitled page"


async def parse_and_save(url: str) -> ParsedPage:
    async with aiohttp.ClientSession() as client:
        async with client.get(url, headers={"User-Agent": "BookcrossingParser/1.0"}, timeout=20) as response:
            response.raise_for_status()
            html = await response.text()
    page = ParsedPage(url=url, title=extract_title(html))
    with Session(engine) as session:
        session.add(page)
        session.commit()
        session.refresh(page)
    print(f"{page.url}: {page.title}")
    return page


async def main() -> None:
    init_db()
    started_at = perf_counter()
    await asyncio.gather(*(parse_and_save(url) for url in URLS))
    print({"approach": "asyncio", "seconds": round(perf_counter() - started_at, 6)})


if __name__ == "__main__":
    asyncio.run(main())
