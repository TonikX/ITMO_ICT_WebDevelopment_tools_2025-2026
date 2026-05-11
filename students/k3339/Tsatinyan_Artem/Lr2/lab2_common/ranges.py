from __future__ import annotations

import os

DEFAULT_LIMIT = 10_000_000_000_000
DEFAULT_WORKERS = min(8, os.cpu_count() or 1)


def normalize_workers(workers: int, total_units: int) -> int:
    if workers < 1:
        raise ValueError("workers must be greater than zero")
    if total_units < 1:
        raise ValueError("total_units must be greater than zero")
    return min(workers, total_units)


def split_ranges(limit: int, workers: int) -> list[tuple[int, int]]:
    workers = normalize_workers(workers, limit)
    base_chunk = limit // workers
    remainder = limit % workers

    ranges: list[tuple[int, int]] = []
    start = 1
    for index in range(workers):
        chunk_size = base_chunk + (1 if index < remainder else 0)
        end = start + chunk_size - 1
        ranges.append((start, end))
        start = end + 1

    return ranges


def range_sum(start: int, end: int) -> int:
    amount = end - start + 1
    return (start + end) * amount // 2

