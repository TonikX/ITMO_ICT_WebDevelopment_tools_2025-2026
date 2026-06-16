import multiprocessing
import time
from urllib.request import Request, urlopen

from parser_utils import chunk_urls, extract_title, save_parsed_page

PARSER_TYPE = "multiprocessing"
REQUEST_TIMEOUT_SECONDS = 10


def _load_html(url: str) -> str:
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="replace")


def parse_and_save(url: str) -> dict:
    try:
        title = extract_title(_load_html(url))
        result = save_parsed_page(url, title, PARSER_TYPE)
        print(f"[{PARSER_TYPE}] {url} -> {title}")
        return result
    except Exception as exc:
        error = str(exc)
        result = save_parsed_page(url, f"ERROR: {error}"[:255], PARSER_TYPE)
        result["error"] = error
        print(f"[{PARSER_TYPE}] {url} -> ERROR: {error}")
        return result


def _parse_chunk(urls: list[str]) -> list[dict]:
    return [parse_and_save(url) for url in urls]


def run_multiprocessing_parsing(urls: list[str]) -> dict:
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
