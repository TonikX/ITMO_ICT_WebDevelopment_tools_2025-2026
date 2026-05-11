from __future__ import annotations

import argparse
import asyncio
from time import perf_counter

from lab2_common.ranges import DEFAULT_LIMIT, DEFAULT_WORKERS, range_sum, split_ranges


async def calculate_sum(start: int, end: int) -> int:
    await asyncio.sleep(0)
    return range_sum(start, end)


async def run_async(limit: int, workers: int) -> tuple[int, float, int]:
    ranges = split_ranges(limit, workers)

    started_at = perf_counter()
    tasks = [
        asyncio.create_task(calculate_sum(start, end))
        for start, end in ranges
    ]
    partial_sums = await asyncio.gather(*tasks)

    return sum(partial_sums), perf_counter() - started_at, len(ranges)


def main() -> None:
    parser = argparse.ArgumentParser(description="Calculate sum using asyncio.")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    args = parser.parse_args()

    total, elapsed, chunks_count = asyncio.run(run_async(args.limit, args.workers))
    expected = range_sum(1, args.limit)

    print(f"Approach: asyncio")
    print(f"Chunks: {chunks_count}")
    print(f"Sum: {total}")
    print(f"Expected: {expected}")
    print(f"Correct: {total == expected}")
    print(f"Elapsed: {elapsed:.6f} seconds")


if __name__ == "__main__":
    main()

