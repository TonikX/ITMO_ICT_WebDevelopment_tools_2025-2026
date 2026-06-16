import multiprocessing
import time
from urllib.request import Request, urlopen

from sqlmodel import Session

from database import engine
from models import ParsedPage
from parser_utils import chunk_urls, ensure_parsed_pages_table, extract_title

PARSER_TYPE = "multiprocessing"
REQUEST_TIMEOUT_SECONDS = 10


def _load_html(url: str) -> str:
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="replace")


def parse_and_save(url: str) -> dict:
    try:
        html = _load_html(url)
        title = extract_title(html)
        with Session(engine) as session:
            parsed_page = ParsedPage(url=url, title=title, parser_type=PARSER_TYPE)
            session.add(parsed_page)
            session.commit()
            session.refresh(parsed_page)

        print(f"[{PARSER_TYPE}] {url} -> {title}")
        return parsed_page.model_dump()
    except Exception as exc:
        error = str(exc)
        print(f"[{PARSER_TYPE}] {url} -> ERROR: {error}")
        return {"url": url, "title": None, "parser_type": PARSER_TYPE, "error": error}


def _parse_chunk(urls: list[str]) -> list[dict]:
    return [parse_and_save(url) for url in urls]


def run_multiprocessing_parsing(urls: list[str]) -> dict:
    ensure_parsed_pages_table()
    started_at = time.perf_counter()
    chunks = chunk_urls(urls, multiprocessing.cpu_count())

    if not chunks:
        return {"parser_type": PARSER_TYPE, "elapsed_seconds": 0.0, "results": []}

    with multiprocessing.Pool(processes=len(chunks)) as pool:
        chunk_results = pool.map(_parse_chunk, chunks)

    results = [result for chunk in chunk_results for result in chunk]
    return {
        "parser_type": PARSER_TYPE,
        "elapsed_seconds": round(time.perf_counter() - started_at, 4),
        "results": results,
    }
