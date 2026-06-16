from __future__ import annotations

import multiprocessing
import time


LIMIT = 10_000_000_000_000
WORKERS = multiprocessing.cpu_count()


def calculate_sum(bounds: tuple[int, int]) -> int:
    start, end = bounds
    return (start + end) * (end - start + 1) // 2


def split_range(limit: int, workers: int) -> list[tuple[int, int]]:
    chunk_size = limit // workers
    ranges = []

    for index in range(workers):
        start = index * chunk_size + 1
        end = limit if index == workers - 1 else (index + 1) * chunk_size
        ranges.append((start, end))

    return ranges


def main() -> None:
    started_at = time.perf_counter()
    ranges = split_range(LIMIT, WORKERS)

    with multiprocessing.Pool(processes=WORKERS) as pool:
        parts = pool.map(calculate_sum, ranges)

    total = sum(parts)
    elapsed = time.perf_counter() - started_at

    print(f"Approach: multiprocessing")
    print(f"Workers: {WORKERS}")
    print(f"Sum: {total}")
    print(f"Elapsed: {elapsed:.6f} seconds")


if __name__ == "__main__":
    main()
