from html import unescape

import aiohttp
import requests
from bs4 import BeautifulSoup


def parse_fields(page_html: str):
    soup = BeautifulSoup(page_html, "html.parser")
    link = soup.select_one('[data-testid="issue-pr-title-link"]')
    if link:
        title = link.get_text(" ", strip=True)
    else:
        og = soup.find("meta", attrs={"property": "og:title"})
        raw = og.get("content") if og else None
        title = unescape(str(raw).strip()) if raw else ""
        if not title and soup.title:
            title = soup.title.get_text(strip=True)
    return (title or "")[:255] or "(no title)"


def load_html_sync(url: str):
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    return parse_fields(response.text)


async def load_html_async(session: aiohttp.ClientSession, url: str):
    async with session.get(url, timeout=aiohttp.ClientTimeout(20)) as response:
        response.raise_for_status()
        return parse_fields(await response.text())
