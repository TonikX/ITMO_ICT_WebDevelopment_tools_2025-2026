from __future__ import annotations

import multiprocessing
import time

try:
    from .common import build_parser, calculate_range_sum, print_result, split_range, sum_partials
except ImportError:
    from common import build_parser, calculate_range_sum, print_result, split_range, sum_partials


def calculate_sum(start: int, end: int, method: str = "formula") -> int:
    return calculate_range_sum(start, end, method)


def _calculate_range(args: tuple[int, int, str]) -> int:
    start, end, method = args
    return calculate_sum(start, end, method)


def run(workers: int, limit: int, method: str = "formula") -> tuple[int, float]:
    ranges = split_range(limit, workers)
    started_at = time.perf_counter()

    with multiprocessing.Pool(processes=min(workers, len(ranges))) as pool:
        partial_sums = pool.map(_calculate_range, [(start, end, method) for start, end in ranges])

    elapsed = time.perf_counter() - started_at
    return sum_partials(partial_sums), elapsed


def main() -> None:
    parser = build_parser("Sum numbers with multiprocessing")
    args = parser.parse_args()
    result, elapsed = run(workers=args.workers, limit=args.limit, method=args.method)
    print_result("multiprocessing", args.limit, args.workers, args.method, result, elapsed)


if __name__ == "__main__":
    main()
