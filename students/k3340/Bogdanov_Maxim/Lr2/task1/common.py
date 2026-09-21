from __future__ import annotations

import argparse
from collections.abc import Sequence

TARGET_LIMIT = 10_000_000_000_000
DEFAULT_WORKERS = 4


def split_range(limit: int, workers: int) -> list[tuple[int, int]]:
    if limit < 1:
        raise ValueError("limit must be a positive integer")
    if workers < 1:
        raise ValueError("workers must be a positive integer")

    worker_count = min(workers, limit)
    chunk_size, remainder = divmod(limit, worker_count)
    ranges: list[tuple[int, int]] = []
    start = 1

    for index in range(worker_count):
        current_size = chunk_size + (1 if index < remainder else 0)
        end = start + current_size - 1
        ranges.append((start, end))
        start = end + 1

    return ranges


def arithmetic_sum(start: int, end: int) -> int:
    if start > end:
        return 0
    count = end - start + 1
    return (start + end) * count // 2


def iterative_sum(start: int, end: int) -> int:
    if start > end:
        return 0
    return sum(range(start, end + 1))


def calculate_range_sum(start: int, end: int, method: str) -> int:
    if method == "formula":
        return arithmetic_sum(start, end)
    if method == "iterative":
        return iterative_sum(start, end)
    raise ValueError("method must be 'formula' or 'iterative'")


def expected_sum(limit: int) -> int:
    return arithmetic_sum(1, limit)


def build_parser(description: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--limit", type=int, default=TARGET_LIMIT)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    parser.add_argument("--method", choices=["formula", "iterative"], default="formula")
    return parser


def print_result(approach: str, limit: int, workers: int, method: str, result: int, elapsed: float) -> None:
    expected = expected_sum(limit)
    print(f"approach={approach}")
    print(f"method={method}")
    print(f"limit={limit}")
    print(f"workers={workers}")
    print(f"result={result}")
    print(f"expected={expected}")
    print(f"correct={result == expected}")
    print(f"elapsed_seconds={elapsed:.6f}")


def sum_partials(values: Sequence[int]) -> int:
    return sum(values)
