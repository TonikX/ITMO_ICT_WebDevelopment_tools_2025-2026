from __future__ import annotations

import threading
import time

try:
    from .common import build_parser, calculate_range_sum, print_result, split_range, sum_partials
except ImportError:
    from common import build_parser, calculate_range_sum, print_result, split_range, sum_partials


def calculate_sum(start: int, end: int, method: str = "formula") -> int:
    return calculate_range_sum(start, end, method)


def run(workers: int, limit: int, method: str = "formula") -> tuple[int, float]:
    ranges = split_range(limit, workers)
    partial_sums = [0] * len(ranges)
    threads: list[threading.Thread] = []
    started_at = time.perf_counter()

    def worker(index: int, start: int, end: int) -> None:
        partial_sums[index] = calculate_sum(start, end, method)

    for index, (start, end) in enumerate(ranges):
        thread = threading.Thread(target=worker, args=(index, start, end))
        thread.start()
        threads.append(thread)

    for thread in threads:
        thread.join()

    elapsed = time.perf_counter() - started_at
    return sum_partials(partial_sums), elapsed


def main() -> None:
    parser = build_parser("Sum numbers with threading")
    args = parser.parse_args()
    result, elapsed = run(workers=args.workers, limit=args.limit, method=args.method)
    print_result("threading", args.limit, args.workers, args.method, result, elapsed)


if __name__ == "__main__":
    main()
