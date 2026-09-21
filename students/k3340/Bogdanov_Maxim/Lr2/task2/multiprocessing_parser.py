from __future__ import annotations

import multiprocessing

try:
    from .common import Approach, ParseResult, build_parser, chunked, init_database, now, parse_and_save as common_parse_and_save, parse_urls, print_summary
except ImportError:
    from common import Approach, ParseResult, build_parser, chunked, init_database, now, parse_and_save as common_parse_and_save, parse_urls, print_summary


APPROACH: Approach = "multiprocessing"


def parse_and_save(url: str) -> ParseResult:
    return common_parse_and_save(url, APPROACH)


def _parse_group(urls: list[str]) -> tuple[int, int]:
    saved_count = 0
    error_count = 0

    for url in urls:
        try:
            parse_and_save(url)
        except Exception as exc:
            error_count += 1
            print(f"[{APPROACH}] failed url={url} error={exc}")
        else:
            saved_count += 1

    return saved_count, error_count


def run(urls: list[str], workers: int) -> tuple[int, int, float]:
    init_database()
    groups = chunked(urls, workers)
    started_at = now()

    with multiprocessing.Pool(processes=min(workers, len(groups))) as pool:
        counters = pool.map(_parse_group, groups)

    elapsed = now() - started_at
    saved_count = sum(saved for saved, _ in counters)
    error_count = sum(errors for _, errors in counters)
    return saved_count, error_count, elapsed


def main() -> None:
    parser = build_parser("Parse pages with multiprocessing")
    args = parser.parse_args()
    urls = parse_urls(args.urls, args.url_source)
    saved_count, error_count, elapsed = run(urls=urls, workers=args.workers)
    print_summary(APPROACH, len(urls), args.workers, saved_count, error_count, elapsed)


if __name__ == "__main__":
    main()
