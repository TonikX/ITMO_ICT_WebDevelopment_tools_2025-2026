from __future__ import annotations

import argparse
import asyncio
import multiprocessing
from time import perf_counter
from typing import Any

from lab2_common.db import save_page_title
from lab2_common.page_title import extract_title
from lab2_common.sync_http import fetch_html_sync
from lab2_common.urls import DEFAULT_URLS, split_urls


def parse_and_save(url: str, save_to_db: bool = True) -> dict[str, Any]:
    html = fetch_html_sync(url)
    title = extract_title(html, fallback=url)

    if save_to_db:
        result = asyncio.run(save_page_title(url, title, "multiprocessing"))
    else:
        result = {"book_id": None, "url": url, "title": title}

    print(f"[multiprocessing] saved book_id={result['book_id']} title={result['title']}")
    return result


def _parse_chunk(payload: tuple[list[str], bool]) -> list[dict[str, Any]]:
    urls, save_to_db = payload
    results: list[dict[str, Any]] = []
    for url in urls:
        try:
            results.append(parse_and_save(url, save_to_db=save_to_db))
        except Exception as exc:
            results.append({"url": url, "error": repr(exc)})
    return results


def run(urls: list[str], workers: int, save_to_db: bool = True) -> tuple[list[dict[str, Any]], float]:
    chunks = split_urls(urls, workers)
    payloads = [(chunk, save_to_db) for chunk in chunks]

    started_at = perf_counter()
    with multiprocessing.Pool(processes=len(chunks)) as pool:
        nested_results = pool.map(_parse_chunk, payloads)

    results = [result for chunk_results in nested_results for result in chunk_results]
    return results, perf_counter() - started_at


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse pages using multiprocessing.")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--url", dest="urls", action="append")
    parser.add_argument("--dry-run", action="store_true", help="Parse pages without saving to DB.")
    args = parser.parse_args()

    urls = args.urls or DEFAULT_URLS
    results, elapsed = run(urls, args.workers, save_to_db=not args.dry_run)
    errors_count = sum(1 for result in results if "error" in result)

    print(f"Approach: multiprocessing")
    print(f"URLs: {len(urls)}")
    print(f"Saved: {len(results) - errors_count}")
    print(f"Errors: {errors_count}")
    for result in results:
        if "error" in result:
            print(f"Error for {result['url']}: {result['error']}")
    print(f"Elapsed: {elapsed:.6f} seconds")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
