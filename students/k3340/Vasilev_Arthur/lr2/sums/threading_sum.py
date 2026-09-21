import argparse
import threading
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


def calculate_sum(start: int, end: int) -> int:
    return range_sum(start, end)


def run(limit: int = LIMIT, workers: int = DEFAULT_WORKERS) -> tuple[int, float]:
    ranges = split_range(limit, workers)
    partial_sums = [0] * len(ranges)

    def worker(index: int, start: int, end: int) -> None:
        partial_sums[index] = calculate_sum(start, end)

    started = perf_counter()
    threads = [
        threading.Thread(target=worker, args=(index, start, end))
        for index, (start, end) in enumerate(ranges)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    elapsed = perf_counter() - started

    result = combine(partial_sums)
    validate_result(result, limit)
    return result, elapsed


def main() -> None:
    parser = argparse.ArgumentParser(description="Сумма с использованием threading")
    parser.add_argument("--limit", type=int, default=LIMIT)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    args = parser.parse_args()

    result, elapsed = run(args.limit, args.workers)
    print_result("threading", result, elapsed, args.workers)


if __name__ == "__main__":
    main()
