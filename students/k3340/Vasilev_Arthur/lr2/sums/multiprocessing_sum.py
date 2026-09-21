import argparse
import multiprocessing as mp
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


def _worker(index: int, start: int, end: int, queue: mp.Queue) -> None:
    queue.put((index, calculate_sum(start, end)))


def run(limit: int = LIMIT, workers: int = DEFAULT_WORKERS) -> tuple[int, float]:
    ranges = split_range(limit, workers)
    queue: mp.Queue = mp.Queue()
    processes = [
        mp.Process(target=_worker, args=(index, start, end, queue))
        for index, (start, end) in enumerate(ranges)
    ]

    started = perf_counter()
    for process in processes:
        process.start()

    partial_sums = [0] * len(ranges)
    for _ in processes:
        index, value = queue.get()
        partial_sums[index] = value

    for process in processes:
        process.join()
    elapsed = perf_counter() - started
    queue.close()

    result = combine(partial_sums)
    validate_result(result, limit)
    return result, elapsed


def main() -> None:
    parser = argparse.ArgumentParser(description="Сумма с использованием multiprocessing")
    parser.add_argument("--limit", type=int, default=LIMIT)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    args = parser.parse_args()

    result, elapsed = run(args.limit, args.workers)
    print_result("multiprocessing", result, elapsed, args.workers)


if __name__ == "__main__":
    mp.freeze_support()
    main()
