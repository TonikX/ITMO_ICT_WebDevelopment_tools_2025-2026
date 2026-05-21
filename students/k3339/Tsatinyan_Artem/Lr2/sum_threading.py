from __future__ import annotations

import argparse
import threading
from time import perf_counter

from lab2_common.ranges import DEFAULT_LIMIT, DEFAULT_WORKERS, range_sum, split_ranges


def calculate_sum(start: int, end: int) -> int:
    return range_sum(start, end)


def run(limit: int, workers: int) -> tuple[int, float, int]:
    ranges = split_ranges(limit, workers)
    results = [0 for _ in ranges]

    def worker(index: int, start: int, end: int) -> None:
        results[index] = calculate_sum(start, end)

    started_at = perf_counter()
    threads = [
        threading.Thread(
            target=worker,
            args=(index, start, end),
            name=f"sum-thread-{index + 1}",
        )
        for index, (start, end) in enumerate(ranges)
    ]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    return sum(results), perf_counter() - started_at, len(ranges)


def main() -> None:
    parser = argparse.ArgumentParser(description="Calculate sum using threading.")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    args = parser.parse_args()

    total, elapsed, chunks_count = run(args.limit, args.workers)
    expected = range_sum(1, args.limit)

    print(f"Approach: threading")
    print(f"Chunks: {chunks_count}")
    print(f"Sum: {total}")
    print(f"Expected: {expected}")
    print(f"Correct: {total == expected}")
    print(f"Elapsed: {elapsed:.6f} seconds")


if __name__ == "__main__":
    main()

