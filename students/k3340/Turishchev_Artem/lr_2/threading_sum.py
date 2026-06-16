from __future__ import annotations

import threading
import time


LIMIT = 10_000_000_000_000
WORKERS = 8


def calculate_sum(start: int, end: int) -> int:
    return (start + end) * (end - start + 1) // 2


def split_range(limit: int, workers: int) -> list[tuple[int, int]]:
    chunk_size = limit // workers
    ranges = []

    for index in range(workers):
        start = index * chunk_size + 1
        end = limit if index == workers - 1 else (index + 1) * chunk_size
        ranges.append((start, end))

    return ranges


def worker(index: int, start: int, end: int, results: list[int]) -> None:
    results[index] = calculate_sum(start, end)


def main() -> None:
    started_at = time.perf_counter()
    ranges = split_range(LIMIT, WORKERS)
    results = [0] * WORKERS
    threads = [
        threading.Thread(target=worker, args=(index, start, end, results))
        for index, (start, end) in enumerate(ranges)
    ]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    total = sum(results)
    elapsed = time.perf_counter() - started_at

    print(f"Approach: threading")
    print(f"Workers: {WORKERS}")
    print(f"Sum: {total}")
    print(f"Elapsed: {elapsed:.6f} seconds")


if __name__ == "__main__":
    main()
