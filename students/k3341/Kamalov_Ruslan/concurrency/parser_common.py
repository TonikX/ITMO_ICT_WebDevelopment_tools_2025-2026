from collections.abc import Iterable
from time import perf_counter

import requests
from bs4 import BeautifulSoup
from sqlmodel import Session

from app.db.session import engine, init_db
from app.models.parsed_page import ParsedPage

URLS = [
    "https://www.python.org",
    "https://fastapi.tiangolo.com",
    "https://sqlmodel.tiangolo.com",
]

HEADERS = {"User-Agent": "BookcrossingParser/1.0"}


def extract_title(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    return "Untitled page"


def parse_and_save(url: str) -> ParsedPage:
    response = requests.get(url, headers=HEADERS, timeout=20)
    response.raise_for_status()
    page = ParsedPage(url=url, title=extract_title(response.text))
    with Session(engine) as session:
        session.add(page)
        session.commit()
        session.refresh(page)
    print(f"{page.url}: {page.title}")
    return page


def run_and_measure(name: str, worker) -> None:
    init_db()
    started_at = perf_counter()
    worker(URLS)
    print({"approach": name, "seconds": round(perf_counter() - started_at, 6)})


def chunks(items: list[str], count: int) -> Iterable[list[str]]:
    size = max(1, len(items) // count)
    for index in range(0, len(items), size):
        yield items[index : index + size]
