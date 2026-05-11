from __future__ import annotations

import argparse
import asyncio
import threading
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
        result = asyncio.run(save_page_title(url, title, "threading"))
    else:
        result = {"book_id": None, "url": url, "title": title}

    print(f"[threading] saved book_id={result['book_id']} title={result['title']}")
    return result


def _parse_chunk(
    urls: list[str],
    save_to_db: bool,
    results: list[dict[str, Any]],
    results_lock: threading.Lock,
) -> None:
    local_results: list[dict[str, Any]] = []
    for url in urls:
        try:
            local_results.append(parse_and_save(url, save_to_db=save_to_db))
        except Exception as exc:
            local_results.append({"url": url, "error": repr(exc)})

    with results_lock:
        results.extend(local_results)


def run(urls: list[str], workers: int, save_to_db: bool = True) -> tuple[list[dict[str, Any]], float]:
    chunks = split_urls(urls, workers)
    results: list[dict[str, Any]] = []
    results_lock = threading.Lock()

    started_at = perf_counter()
    threads = [
        threading.Thread(
            target=_parse_chunk,
            args=(chunk, save_to_db, results, results_lock),
            name=f"parser-thread-{index + 1}",
        )
        for index, chunk in enumerate(chunks)
    ]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    return results, perf_counter() - started_at


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse pages using threading.")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--url", dest="urls", action="append")
    parser.add_argument("--dry-run", action="store_true", help="Parse pages without saving to DB.")
    args = parser.parse_args()

    urls = args.urls or DEFAULT_URLS
    results, elapsed = run(urls, args.workers, save_to_db=not args.dry_run)
    errors_count = sum(1 for result in results if "error" in result)

    print(f"Approach: threading")
    print(f"URLs: {len(urls)}")
    print(f"Saved: {len(results) - errors_count}")
    print(f"Errors: {errors_count}")
    for result in results:
        if "error" in result:
            print(f"Error for {result['url']}: {result['error']}")
    print(f"Elapsed: {elapsed:.6f} seconds")


if __name__ == "__main__":
    main()
