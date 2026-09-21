import argparse
import asyncio
from time import perf_counter

from sums.common import (
    DEFAULT_WORKERS,
    LIMIT,
    combine,
    print_result,
    range_sum,
    split_range,
    validate_result,
)


async def calculate_sum(start: int, end: int) -> int:
    await asyncio.sleep(0)
    return range_sum(start, end)


async def _run_async(limit: int, workers: int) -> tuple[int, float]:
    ranges = split_range(limit, workers)
    started = perf_counter()
    partial_sums = await asyncio.gather(
        *(calculate_sum(start, end) for start, end in ranges)
    )
    elapsed = perf_counter() - started

    result = combine(partial_sums)
    validate_result(result, limit)
    return result, elapsed


def run(limit: int = LIMIT, workers: int = DEFAULT_WORKERS) -> tuple[int, float]:
    return asyncio.run(_run_async(limit, workers))


def main() -> None:
    parser = argparse.ArgumentParser(description="Сумма с использованием asyncio")
    parser.add_argument("--limit", type=int, default=LIMIT)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    args = parser.parse_args()

    result, elapsed = run(args.limit, args.workers)
    print_result("asyncio", result, elapsed, args.workers)


if __name__ == "__main__":
    main()
