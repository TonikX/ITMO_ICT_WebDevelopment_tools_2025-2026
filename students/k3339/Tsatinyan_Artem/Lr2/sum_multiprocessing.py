from __future__ import annotations

import argparse
import multiprocessing
from time import perf_counter

from lab2_common.ranges import DEFAULT_LIMIT, DEFAULT_WORKERS, range_sum, split_ranges


def calculate_sum(start: int, end: int) -> int:
    return range_sum(start, end)


def run(limit: int, workers: int) -> tuple[int, float, int]:
    ranges = split_ranges(limit, workers)

    started_at = perf_counter()
    with multiprocessing.Pool(processes=len(ranges)) as pool:
        partial_sums = pool.starmap(calculate_sum, ranges)

    return sum(partial_sums), perf_counter() - started_at, len(ranges)


def main() -> None:
    parser = argparse.ArgumentParser(description="Calculate sum using multiprocessing.")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    args = parser.parse_args()

    total, elapsed, chunks_count = run(args.limit, args.workers)
    expected = range_sum(1, args.limit)

    print(f"Approach: multiprocessing")
    print(f"Chunks: {chunks_count}")
    print(f"Sum: {total}")
    print(f"Expected: {expected}")
    print(f"Correct: {total == expected}")
    print(f"Elapsed: {elapsed:.6f} seconds")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()

