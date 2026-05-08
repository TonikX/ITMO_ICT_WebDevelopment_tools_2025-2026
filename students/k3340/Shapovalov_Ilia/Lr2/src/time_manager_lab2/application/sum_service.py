import asyncio
import time
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

from time_manager_lab2.domain.models import Approach, SumResult

DEFAULT_LIMIT = 10_000_000_000_000
DEFAULT_WORKERS = 8


def arithmetic_sum(start: int, end: int) -> int:
    if end < start:
        return 0
    count = end - start + 1
    return (start + end) * count // 2


def chunk_ranges(limit: int, workers: int) -> list[tuple[int, int]]:
    chunk_size = limit // workers
    ranges: list[tuple[int, int]] = []
    start = 1
    for worker_index in range(workers):
        end = limit if worker_index == workers - 1 else start + chunk_size - 1
        ranges.append((start, end))
        start = end + 1
    return ranges


def sum_ranges(ranges: Iterable[tuple[int, int]]) -> int:
    return sum(arithmetic_sum(start, end) for start, end in ranges)


def calculate_sum_threading(limit: int = DEFAULT_LIMIT, workers: int = DEFAULT_WORKERS) -> SumResult:
    started_at = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as executor:
        partials = executor.map(lambda bounds: arithmetic_sum(*bounds), chunk_ranges(limit, workers))
    result = sum(partials)
    return SumResult(Approach.threading, limit, workers, result, time.perf_counter() - started_at)


def calculate_sum_multiprocessing(limit: int = DEFAULT_LIMIT, workers: int = DEFAULT_WORKERS) -> SumResult:
    started_at = time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as executor:
        partials = executor.map(_sum_bounds, chunk_ranges(limit, workers))
    result = sum(partials)
    return SumResult(Approach.multiprocessing, limit, workers, result, time.perf_counter() - started_at)


async def calculate_sum_async(limit: int = DEFAULT_LIMIT, workers: int = DEFAULT_WORKERS) -> SumResult:
    started_at = time.perf_counter()
    tasks = [asyncio.to_thread(arithmetic_sum, start, end) for start, end in chunk_ranges(limit, workers)]
    partials = await asyncio.gather(*tasks)
    result = sum(partials)
    return SumResult(Approach.async_io, limit, workers, result, time.perf_counter() - started_at)


def _sum_bounds(bounds: tuple[int, int]) -> int:
    return arithmetic_sum(*bounds)
