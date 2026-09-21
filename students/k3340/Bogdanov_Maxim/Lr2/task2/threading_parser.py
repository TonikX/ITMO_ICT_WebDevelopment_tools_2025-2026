from __future__ import annotations

import threading

try:
    from .common import Approach, ParseResult, build_parser, chunked, init_database, now, parse_and_save as common_parse_and_save, parse_urls, print_summary
except ImportError:
    from common import Approach, ParseResult, build_parser, chunked, init_database, now, parse_and_save as common_parse_and_save, parse_urls, print_summary


APPROACH: Approach = "threading"


def parse_and_save(url: str) -> ParseResult:
    return common_parse_and_save(url, APPROACH)


def _worker(urls: list[str], approach: Approach, results: list, errors: list[str], lock: threading.Lock) -> None:
    for url in urls:
        try:
            result = parse_and_save(url)
        except Exception as exc:
            with lock:
                errors.append(f"{url}: {exc}")
            continue

        with lock:
            results.append(result)


def run(urls: list[str], workers: int) -> tuple[int, int, float]:
    init_database()
    started_at = now()
    results: list = []
    errors: list[str] = []
    lock = threading.Lock()
    threads: list[threading.Thread] = []

    for group in chunked(urls, workers):
        thread = threading.Thread(target=_worker, args=(group, APPROACH, results, errors, lock))
        thread.start()
        threads.append(thread)

    for thread in threads:
        thread.join()

    elapsed = now() - started_at
    return len(results), len(errors), elapsed


def main() -> None:
    parser = build_parser("Parse pages with threading")
    args = parser.parse_args()
    urls = parse_urls(args.urls, args.url_source)
    saved_count, error_count, elapsed = run(urls=urls, workers=args.workers)
    print_summary(APPROACH, len(urls), args.workers, saved_count, error_count, elapsed)


if __name__ == "__main__":
    main()
