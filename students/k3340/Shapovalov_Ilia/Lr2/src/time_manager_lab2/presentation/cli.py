import argparse
import asyncio
from collections.abc import Sequence

from sqlalchemy.orm import Session

from time_manager_lab2.application.parsing_service import (
    DEFAULT_URLS,
    parse_with_async,
    parse_with_multiprocessing,
    parse_with_threading,
)
from time_manager_lab2.application.sum_service import (
    DEFAULT_LIMIT,
    DEFAULT_WORKERS,
    calculate_sum_async,
    calculate_sum_multiprocessing,
    calculate_sum_threading,
)
from time_manager_lab2.domain.models import Approach, ParseResult, SumResult
from time_manager_lab2.infra.persistence.database import SessionFactory, create_schema
from time_manager_lab2.infra.persistence.repository import ParsedPageRepository


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "sum":
        print_sum_results(run_sum(args.approach, args.limit, args.workers))
        return
    if args.command == "parse":
        print_parse_results(run_parse(args.approach, args.urls, args.workers))
        return
    parser.print_help()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Lab 2 runner")
    subparsers = parser.add_subparsers(dest="command")

    sum_parser = subparsers.add_parser("sum", help="Calculate sum with selected approach")
    sum_parser.add_argument("--approach", choices=["threading", "multiprocessing", "async", "all"], default="all")
    sum_parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    sum_parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)

    parse_parser = subparsers.add_parser("parse", help="Parse pages and save titles to database")
    parse_parser.add_argument("--approach", choices=["threading", "multiprocessing", "async", "all"], default="all")
    parse_parser.add_argument("--url", action="append", dest="urls", default=None)
    parse_parser.add_argument("--workers", type=int, default=4)

    return parser


def run_sum(approach: str, limit: int = DEFAULT_LIMIT, workers: int = DEFAULT_WORKERS) -> list[SumResult]:
    results: list[SumResult] = []
    if approach in {"threading", "all"}:
        results.append(calculate_sum_threading(limit, workers))
    if approach in {"multiprocessing", "all"}:
        results.append(calculate_sum_multiprocessing(limit, workers))
    if approach in {"async", "all"}:
        results.append(asyncio.run(calculate_sum_async(limit, workers)))
    return results


def run_parse(approach: str, urls: Sequence[str] | None = None, workers: int = 4) -> list[ParseResult]:
    create_schema()
    target_urls = list(urls or DEFAULT_URLS)
    with SessionFactory() as session:
        return _run_parse_with_session(session, approach, target_urls, workers)


def _run_parse_with_session(
    session: Session,
    approach: str,
    urls: Sequence[str],
    workers: int,
) -> list[ParseResult]:
    repository = ParsedPageRepository(session)
    results: list[ParseResult] = []
    if approach in {"threading", "all"}:
        results.append(parse_with_threading(repository, urls, workers))
    if approach in {"multiprocessing", "all"}:
        results.append(parse_with_multiprocessing(repository, urls, workers))
    if approach in {"async", "all"}:
        results.append(asyncio.run(parse_with_async(repository, urls)))
    return results


def print_sum_results(results: Sequence[SumResult]) -> None:
    expected = DEFAULT_LIMIT * (DEFAULT_LIMIT + 1) // 2
    for result in results:
        marker = "ok" if result.result == expected and result.limit == DEFAULT_LIMIT else "done"
        print(
            f"{result.approach.value:16} result={result.result} "
            f"workers={result.workers} seconds={result.elapsed_seconds:.6f} {marker}"
        )


def print_parse_results(results: Sequence[ParseResult]) -> None:
    for result in results:
        print(f"{result.approach.value:16} saved={result.saved_count} seconds={result.elapsed_seconds:.6f}")


def run_single_sum(approach: Approach) -> None:
    print_sum_results(run_sum(approach.value))


def run_single_parse(approach: Approach) -> None:
    print_parse_results(run_parse(approach.value))
