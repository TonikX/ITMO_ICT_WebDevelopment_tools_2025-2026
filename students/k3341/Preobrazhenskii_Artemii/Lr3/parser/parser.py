from datetime import datetime, timezone

import requests
from bs4 import BeautifulSoup

USER_AGENT = "Mozilla/5.0"


def extract_fields(html: str) -> tuple[str, str, datetime, int]:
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


def fetch(url: str) -> tuple[str, str, datetime, int]:
    response = requests.get(
        url,
        headers={"User-Agent": USER_AGENT},
        timeout=15,
    )
    response.raise_for_status()
    return extract_fields(response.text)
