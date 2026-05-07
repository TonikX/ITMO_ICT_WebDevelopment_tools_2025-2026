from datetime import datetime, timezone

import aiohttp
import requests
from bs4 import BeautifulSoup

USER_AGENT = "Mozilla/5.0"

URLS = [
    "https://github.com/python/cpython/issues",
    "https://github.com/django/django/issues",
    "https://github.com/pallets/flask/issues",
    "https://github.com/fastapi/fastapi/issues",
    "https://github.com/numpy/numpy/issues",
    "https://github.com/pandas-dev/pandas/issues",
    "https://github.com/pytorch/pytorch/issues",
    "https://github.com/tensorflow/tensorflow/issues",
    "https://github.com/scikit-learn/scikit-learn/issues",
    "https://github.com/encode/httpx/issues",
    "https://github.com/aio-libs/aiohttp/issues",
    "https://github.com/sqlalchemy/sqlalchemy/issues",
]


def extract_fields(html):
    soup = BeautifulSoup(html, "html.parser")

    title = soup.title.get_text(strip=True)[:255] if soup.title else ""

    meta = soup.find("meta", attrs={"property": "og:description"}) or soup.find(
        "meta", attrs={"name": "description"}
    )
    description = meta.get("content", "") if meta else ""

    rel = soup.find("relative-time")
    if rel and rel.get("datetime"):
        deadline = datetime.fromisoformat(rel["datetime"].replace("Z", "+00:00"))
    else:
        deadline = datetime.now(timezone.utc)

    counter = soup.find(class_="Counter")
    digits = "".join(c for c in (counter.get_text() if counter else "") if c.isdigit())
    priority = max(1, min(5, len(digits) or 1))

    return title, description, deadline, priority


def fetch(url):
    response = requests.get(
        url,
        headers={"User-Agent": USER_AGENT},
        timeout=15,
    )
    response.raise_for_status()
    return extract_fields(response.text)


async def afetch(session, url):
    async with session.get(
        url,
        headers={"User-Agent": USER_AGENT},
        timeout=aiohttp.ClientTimeout(total=15),
    ) as response:
        response.raise_for_status()
        html = await response.text()
    return extract_fields(html)
